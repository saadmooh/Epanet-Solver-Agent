# /diagnose Command

## Purpose
Initiates the diagnostic process for the water network. This command triggers the VisionDiagnostic sub-agent to perform visual analysis, identify problems, and cluster them.

## Usage
`/diagnose`

## Parameters
None.

## Workflow (Master Agent)
1. **Update MCP Context**: Sets `mcp_context.toon` status to `diagnosing`.
2. **Invoke VisionDiagnostic**: Triggers the VisionDiagnostic sub-agent.
3. **Monitor Sub-Agent**: Waits for the VisionDiagnostic sub-agent to complete its task.
4. **Update MCP Context**: Upon completion, the VisionDiagnostic sub-agent will update `mcp_context.toon` with the path to `diagnostic_report.toon` and set the status to `diagnosed`.
5. **Report Status**: Informs the user that diagnosis is complete and provides a summary of found problems/clusters (read from `diagnostic_report.toon`).

## Workflow (VisionDiagnostic Sub-Agent)
(Refer to `vision_diagnostic.md` for detailed workflow)

## Example
`/diagnose`