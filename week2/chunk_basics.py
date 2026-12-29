from pathlib import Path

def chunk_text(text, size, overlap):
    step = size - overlap
    return [text[i:i + size] for i in range(0, max(len(text) - overlap, 1), step)]

corpus = Path(__file__).parent / "corpus"
files = list(corpus.rglob("*.md"))
print("markdown files found:", len(files))
if not files:
    raise SystemExit(f"No .md files under {corpus}. Run the Copy-Item step first.")

# prefer the vector-search guide if it exists, otherwise take the biggest file
vs = [f for f in files if "vector-search" in str(f)]
path = max(vs or files, key=lambda p: p.stat().st_size)
text = path.read_text(encoding="utf-8")
print("file:", path.relative_to(corpus))
print("characters:", len(text))

for size, overlap in [(300, 0), (1000, 0), (1000, 150), (3000, 0)]:
    chunks = chunk_text(text, size, overlap)
    print(f"size={size:5} overlap={overlap:4} -> {len(chunks)} chunks")

chunks = chunk_text(text, 1000, 0)
print("\n--- end of chunk 0 ---")
print(repr(chunks[0][-80:]))
print("--- start of chunk 1 ---")
print(repr(chunks[1][:80]))