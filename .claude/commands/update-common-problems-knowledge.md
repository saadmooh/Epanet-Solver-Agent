# Command: update-common-problems-knowledge
## Purpose
Updates the common problems knowledge base with new information about problem occurrences and solution success rates.

## Parameters
- `problem_type` (string, required): The type of problem being updated (e.g., "low_pressure_bottleneck").
- `resolved` (boolean, optional): Set to true if the problem was successfully resolved. Defaults to false.
- `solution_approach` (string, optional): Description of the solution approach used (e.g., "increase_main_diameter").
- `improvement_score` (float, optional): A numerical score indicating the improvement achieved by the solution (0.0 to 1.0).

## Backend Function
`python_function:registries.registry_manager.update_common_problems_knowledge(problem_type="{{problem_type}}", resolved={{resolved}}, solution_approach="{{solution_approach}}", improvement_score={{improvement_score}})`

## Usage Examples
```claude
/update-common-problems-knowledge problem_type:"low_pressure_bottleneck" resolved:true solution_approach:"increase_main_diameter" improvement_score:0.92
/update-common-problems-knowledge problem_type:"dead_end_connectivity" resolved:false
```