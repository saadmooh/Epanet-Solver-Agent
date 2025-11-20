# /solve Command

## Purpose
Initiates the solution generation process for a specific problem cluster. This command triggers the VisionSolution sub-agent to propose modifications to address the identified problems within the specified group.

## Usage
`/solve <group_id>`

## Parameters
- `<group_id>`: (string) The unique identifier of the problem cluster to solve (e.g., `PBL1__PBL5`). This ID is typically obtained from the `diagnostic_report.toon`.

## Workflow (Master Agent)
1. **Validate Group ID**: Checks if the `<group_id>` exists in the current `diagnostic_report.toon`.
2. **Update MCP Context**: Sets `mcp_context.toon`'s `active_group` to the provided `<group_id>` and status to `solving`.
3. **Invoke VisionSolution**: Triggers the VisionSolution sub-agent.
4. **Monitor Sub-Agent**: Waits for the VisionSolution sub-agent to complete its task.
5. **Update MCP Context**: Upon completion, the VisionSolution sub-agent will update `mcp_context.toon` with the path to `solution_proposal.toon` and set the status to `solution_proposed`.
6. **Report Status**: Informs the user that a solution has been proposed for the specified cluster and provides a brief summary of the proposed modifications (read from `solution_proposal.toon`).

## Workflow (VisionSolution Sub-Agent)
(Refer to `vision_solution.md` for detailed workflow)

## Example
`/solve PBL1__PBL5`