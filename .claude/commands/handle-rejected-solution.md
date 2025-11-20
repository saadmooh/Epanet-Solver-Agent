# Command: handle-rejected-solution
## Purpose
Marks a solution as 'rejected' in the file registry, records the reason for rejection, and can include a request for more detailed analysis.

## Parameters
- `filename` (string, required): The name of the file (e.g., cluster_id) whose solution is being rejected.
- `rejection_reason` (string, optional): A description of why the solution was rejected. Defaults to "No specific reason provided".
- `detailed_analysis_request` (string, optional): A specific request for further detailed analysis (e.g., "Analyze pressure in zone J50-J70").
- `analysis_target` (string, optional): The specific component or area to focus the detailed analysis on (e.g., "pipe_P1", "junction_J55").

## Backend Function
`python_function:registries.registry_manager.handle_rejected_solution(filename="{{filename}}", rejection_reason="{{rejection_reason}}", detailed_analysis_request="{{detailed_analysis_request}}", analysis_target="{{analysis_target}}")`

## Usage Examples
```claude
/handle-rejected-solution filename:"PBL1__PBL5" rejection_reason:"Solution introduced new critical problems." detailed_analysis_request:"Investigate new high-pressure zone around J90" analysis_target:"junction_J90"
/handle-rejected-solution filename:"PBL2__PBL6" rejection_reason:"No significant improvement observed."
```