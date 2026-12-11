# 8-Week Agentic AI Course – Setup Notes

## 1. Objective

The objective is to build an AI-assisted Databricks development environment using Antigravity, Databricks CLI, Databricks Asset Bundles (DAB), and Databricks AI Dev Kit.

We want to use an AI agent to assist with real-world Databricks development tasks, such as:
- Creating Databricks Asset Bundle configurations.
- Developing and debugging ETL pipelines.
- Generating Databricks job configurations.
- Validating bundle configurations.
- Troubleshooting development issues.

The goal is to measure whether AI-assisted development improves productivity by comparing our initial baseline with the results in Week 8.

## 2. Environment Setup

| Component | Configuration | Status |
|---|---|---|
| Operating System | Windows | Available |
| IDE | Antigravity | To configure |
| Databricks Workspace | Free Edition | Available |
| Databricks CLI | Installed | Completed |
| Databricks Authentication | Authenticated | Completed |
| Databricks Asset Bundles | Initialized | Completed |
| AI Dev Kit | Databricks AI Dev Kit | Pending |
| MCP Integration | Antigravity MCP | Pending |
| Git Repository | 8_week_agentic_course | In progress |

### Databricks Workspace

- Workspace URL: https://dbc-627cdb39-0314.cloud.databricks.com
- Authentication profile: dbc-627cdb39-0314
- Bundle name: 8_week_agentic_course
- Bundle target: dev

## 3. What We Have Done

### Step 1: Databricks CLI Setup

Installed and verified the Databricks CLI.

Purpose:
- Interact with Databricks from PowerShell.
- Manage workspace resources through commands.
- Validate and deploy Asset Bundles.

### Step 2: Databricks Authentication

Authenticated the Databricks CLI with the Free Edition workspace.

Initially, the CLI returned an invalid refresh token error (`invalid_grant`).

Reauthenticated the correct profile:

`databricks auth login --host https://dbc-627cdb39-0314.cloud.databricks.com --profile dbc-627cdb39-0314`

Verified that authentication was working.

Purpose:
Allow the CLI and development tools to securely communicate with the Databricks workspace.

### Step 3: Databricks Asset Bundle Initialization

Created a fresh Databricks Asset Bundle project in the Git repository.

Repository location:

`C:\LEARNINGS\8-WEEK COURSE\8_week_agentic_course`

Bundle name:

`8_week_agentic_course`

Target:

`dev`

Executed:

`databricks bundle validate`

Purpose:
- Establish a structured Databricks project.
- Manage jobs and pipelines through YAML configuration.
- Enable AI agents to create and modify Databricks resources.
- Validate configurations before deployment.

Note: Bundle validation checks configuration correctness; it does not deploy resources.

## 4. Why Are We Doing This?

We are preparing an AI-assisted development workflow.

Without AI Dev Kit, an AI coding agent may not have sufficient Databricks-specific development instructions and workflows.

With AI Dev Kit and MCP integration, the agent can use Databricks-specific capabilities to assist with development.

Expected workflow:

1. Give a development requirement to Antigravity.
2. AI agent understands the requirement and project structure.
3. Agent uses Databricks skills and MCP capabilities.
4. Agent generates or modifies project files.
5. Databricks CLI validates the bundle.
6. Developer reviews and approves the changes.

The objective is to reduce repetitive development effort while maintaining code quality and developer control.