"""Load Yelp business.jsonl from UC Volume to Bronze and flattened Silver Delta tables."""

import argparse
import ast
import re
from typing import Dict, List, Optional

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import BooleanType, MapType, StringType

DEFAULT_SOURCE_PATH = "/Volumes/mcp_ai_databricks_catalog/yelp_training/raw_files/business.jsonl"
DEFAULT_BRONZE_TABLE = "mcp_ai_databricks_catalog.yelp_training.bronze_business_b"
DEFAULT_SILVER_TABLE = "mcp_ai_databricks_catalog.yelp_training.silver_business_b"

PROTECTED_TABLES = {
    "mcp_ai_databricks_catalog.yelp_training.bronze_business",
    "mcp_ai_databricks_catalog.yelp_training.silver_business",
}

WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

BASE_COLUMNS = [
    "business_id",
    "name",
    "address",
    "city",
    "state",
    "postal_code",
    "latitude",
    "longitude",
    "stars",
    "review_count",
    "is_open",
    "categories",
]


def _parse_python_dict_str(raw: Optional[str]) -> Optional[Dict[str, Optional[bool]]]:
    """Parse a stringified Python dict (including u'...' keys and True/False/None) into bool map."""
    if raw is None:
        return None
    stripped = raw.strip()
    if not stripped or stripped == "None":
        return None
    parsed = ast.literal_eval(stripped)
    if not isinstance(parsed, dict):
        raise ValueError(f"Expected dict literal in nested attribute, got {type(parsed).__name__}")
    return {
        str(k): (bool(v) if v is not None else None)
        for k, v in parsed.items()
    }


parse_py_dict_udf = F.udf(_parse_python_dict_str, MapType(StringType(), BooleanType()))


def _clean_scalar_attr(col_expr: F.Column) -> F.Column:
    """Strip Python literal quoting (u'...' / '...') and normalize 'None'/empty to NULL."""
    unquoted = F.regexp_replace(F.trim(col_expr), r"^u?'(.*)'$", "$1")
    return F.when((unquoted == "None") | (unquoted == ""), F.lit(None).cast("string")).otherwise(
        unquoted
    )


def _sanitize_col_part(name: str) -> str:
    """Convert attribute/key names to lowercase snake_case SQL-safe identifiers."""
    return re.sub(r"[^a-z0-9_]+", "_", name.strip().lower()).strip("_")


def load_bronze(spark: SparkSession, source_path: str, bronze_table: str) -> int:
    """Read raw business.jsonl into the bronze Delta table and return source line count."""
    if bronze_table in PROTECTED_TABLES:
        raise ValueError(f"Refusing to overwrite protected table: {bronze_table}")

    source_line_count = spark.read.text(source_path).count()

    raw_df = (
        spark.read.json(source_path)
        .withColumn("_source_file", F.col("_metadata.file_path"))
        .withColumn("_ingested_at", F.current_timestamp())
    )

    (
        raw_df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(bronze_table)
    )
    return source_line_count


def _detect_nested_dict_attrs(bronze_df: DataFrame, attr_field_names: List[str]) -> Dict[str, List[str]]:
    """Detect attributes.* fields containing {...} strings and return sorted distinct dict keys."""
    like_checks = [
        F.count(F.when(F.trim(F.col(f"attributes.{name}")).startswith("{"), 1)).alias(name)
        for name in attr_field_names
    ]
    counts_row = bronze_df.select(*like_checks).collect()[0]
    nested_names = [name for name in attr_field_names if counts_row[name] > 0]

    if not nested_names:
        return {}

    parsed_cols = [
        parse_py_dict_udf(F.col(f"attributes.{name}")).alias(f"_tmp_{name}")
        for name in nested_names
    ]
    key_aggs = [
        F.array_sort(
            F.array_distinct(F.flatten(F.collect_set(F.map_keys(F.col(f"_tmp_{name}")))))
        ).alias(name)
        for name in nested_names
    ]
    keys_row = bronze_df.select(*parsed_cols).select(*key_aggs).collect()[0]
    return {name: list(keys_row[name] or []) for name in nested_names}


def build_silver(spark: SparkSession, bronze_table: str, silver_table: str) -> Dict[str, List[str]]:
    """Flatten hours, scalar attributes, and nested dict attributes into the silver Delta table."""
    if silver_table in PROTECTED_TABLES:
        raise ValueError(f"Refusing to overwrite protected table: {silver_table}")

    bronze_df = spark.table(bronze_table)

    hours_fields = [f.name for f in bronze_df.schema["hours"].dataType.fields]
    ordered_hours = [d for d in WEEKDAY_ORDER if d in hours_fields] + [
        d for d in sorted(hours_fields) if d not in WEEKDAY_ORDER
    ]

    attr_fields = [f.name for f in bronze_df.schema["attributes"].dataType.fields]
    nested_attr_keys = _detect_nested_dict_attrs(bronze_df, attr_fields)

    working_df = bronze_df
    tmp_map_cols: Dict[str, str] = {}
    for attr_name in nested_attr_keys:
        tmp_col = f"_parsed_{attr_name}"
        working_df = working_df.withColumn(tmp_col, parse_py_dict_udf(F.col(f"attributes.{attr_name}")))
        tmp_map_cols[attr_name] = tmp_col

    select_exprs: List[F.Column] = [F.col(c) for c in BASE_COLUMNS]

    for day in ordered_hours:
        select_exprs.append(F.col(f"hours.{day}").alias(f"hours_{_sanitize_col_part(day)}"))

    for attr_name in attr_fields:
        attr_prefix = f"attributes_{_sanitize_col_part(attr_name)}"
        if attr_name in nested_attr_keys:
            tmp_col = tmp_map_cols[attr_name]
            for subkey in nested_attr_keys[attr_name]:
                col_name = f"{attr_prefix}_{_sanitize_col_part(subkey)}"
                select_exprs.append(F.element_at(F.col(tmp_col), F.lit(subkey)).alias(col_name))
        else:
            select_exprs.append(
                _clean_scalar_attr(F.col(f"attributes.{attr_name}")).alias(attr_prefix)
            )

    select_exprs.extend(
        [
            F.col("_source_file"),
            F.col("_ingested_at"),
            F.current_timestamp().alias("_silver_processed_at"),
        ]
    )

    silver_df = working_df.select(*select_exprs)
    (
        silver_df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(silver_table)
    )
    return nested_attr_keys


def verify_pipeline(
    spark: SparkSession,
    source_line_count: int,
    bronze_table: str,
    silver_table: str,
    nested_attr_keys: Dict[str, List[str]],
) -> None:
    """Verify source-to-bronze-to-silver row counts, uniqueness, and nested attribute parsing."""
    bronze_df = spark.table(bronze_table)
    silver_df = spark.table(silver_table)

    bronze_count = bronze_df.count()
    silver_count = silver_df.count()
    distinct_ids = silver_df.select("business_id").distinct().count()

    assert bronze_count == source_line_count, (
        f"Bronze count ({bronze_count}) != source line count ({source_line_count})"
    )
    assert silver_count == bronze_count, (
        f"Silver count ({silver_count}) != bronze count ({bronze_count})"
    )
    assert distinct_ids == silver_count, (
        f"Distinct business_id ({distinct_ids}) != silver count ({silver_count})"
    )

    for attr_name, subkeys in nested_attr_keys.items():
        source_dict_rows = bronze_df.filter(
            F.trim(F.col(f"attributes.{attr_name}")).startswith("{")
            & (F.trim(F.col(f"attributes.{attr_name}")) != "{}")
        ).count()
        sub_cols = [
            F.col(f"attributes_{_sanitize_col_part(attr_name)}_{_sanitize_col_part(k)}").isNotNull()
            for k in subkeys
        ]
        any_non_null = sub_cols[0]
        for cond in sub_cols[1:]:
            any_non_null = any_non_null | cond
        flattened_rows = silver_df.filter(any_non_null).count()
        assert flattened_rows == source_dict_rows, (
            f"Nested flatten mismatch for {attr_name}: "
            f"silver non-null={flattened_rows}, bronze dict rows={source_dict_rows}"
        )

    print(
        f"VERIFIED: source_lines={source_line_count}, "
        f"bronze_rows={bronze_count}, silver_rows={silver_count}, "
        f"distinct_business_ids={distinct_ids}, "
        f"silver_columns={len(silver_df.columns)}, "
        f"nested_attributes_flattened={len(nested_attr_keys)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Yelp business.jsonl Bronze & Silver pipeline")
    parser.add_argument("--source-path", default=DEFAULT_SOURCE_PATH)
    parser.add_argument("--bronze-table", default=DEFAULT_BRONZE_TABLE)
    parser.add_argument("--silver-table", default=DEFAULT_SILVER_TABLE)
    args = parser.parse_args()

    spark = SparkSession.builder.getOrCreate()
    source_line_count = load_bronze(spark, args.source_path, args.bronze_table)
    nested_attr_keys = build_silver(spark, args.bronze_table, args.silver_table)
    verify_pipeline(spark, source_line_count, args.bronze_table, args.silver_table, nested_attr_keys)


if __name__ == "__main__":
    main()
