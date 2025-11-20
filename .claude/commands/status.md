# /status Command

## Purpose
Provides a comprehensive overview of the current state of the MCP system, including active problem clusters, their status, and recent activities. It can also display the current network map and relevant logs.

## Usage
`/status`

## Parameters
None.

## Workflow (Master Agent)
1. **Read MCP Context**: Reads `mcp_context.toon` to get the overall system status, active group, and paths to recent reports.
2. **Gather Information**: Collects information from:
   - `diagnostic_report.toon` (for problem clusters)
   - `solution_proposal.toon` (for latest proposed solution)
   - `evaluation.toon` (for latest evaluation result)
   - `registries/files_registry.json` (for file locations)
3. **Generate Summary**: Compiles a human-readable summary of:
   - Current system status (e.g., `initialized`, `diagnosing`, `solution_proposed`, `evaluated`).
   - Active problem group and its progress.
   - List of all identified problem clusters and their individual statuses.
   - Paths to the current `original_map`, `current_before_map`, and `current_after_map`.
   - Recent log entries (if a logging mechanism is in place).
4. **Report Status**: Presents the generated summary to the user.

## Example
`/status`