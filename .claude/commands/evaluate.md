# /evaluate Command

## Purpose
Evaluates the latest proposed solution for a specific problem cluster. This command triggers the VisionEvaluator sub-agent to perform a before-and-after visual comparison and decide on the solution's efficacy.

## Usage
`/evaluate <group_id>`

## Parameters
- `<group_id>`: (string) The unique identifier of the problem cluster whose solution is to be evaluated.

## Workflow (Master Agent)
1. **Validate Group ID**: Checks if the `<group_id>` exists and if a solution has been proposed for it.
2. **Update MCP Context**: Sets `mcp_context.toon`'s `active_group` to the provided `<group_id>` and status to `evaluating`.
3. **Invoke VisionEvaluator**: Triggers the VisionEvaluator sub-agent.
4. **Monitor Sub-Agent**: Waits for the VisionEvaluator sub-agent to complete its task.
5. **Update MCP Context**: Upon completion, the VisionEvaluator sub-agent will update `mcp_context.toon` with the path to `evaluation.toon` and set the status to `evaluated`.
6. **Process Knowledge Update**: If the `evaluation.toon` indicates `decision: ACCEPT`, the Master Agent processes the `knowledge_update` field to update the knowledge base.
7. **Report Status**: Informs the user about the evaluation result (ACCEPT/REJECT/REFINE) and any knowledge base updates.

## Workflow (VisionEvaluator Sub-Agent)
(Refer to `vision_evaluator.md` for detailed workflow)

## Example
`/evaluate PBL1__PBL5`