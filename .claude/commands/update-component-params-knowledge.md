# Command: update-component-params-knowledge
## Purpose
Updates the component parameters knowledge base with information about modifications made and their impact.

## Parameters
- `component_type` (string, required): The type of component modified (e.g., "pipe", "valve").
- `original_value` (string, required): The original value of the parameter.
- `new_value` (string, required): The new value of the parameter.
- `improvement_score` (float, required): A numerical score indicating the improvement achieved by the modification (0.0 to 1.0).
- `problem_type` (string, optional): The type of problem this modification was intended to solve.

## Backend Function
`python_function:registries.registry_manager.update_component_params_knowledge(component_type="{{component_type}}", original_value="{{original_value}}", new_value="{{new_value}}", improvement_score={{improvement_score}}, problem_type="{{problem_type}}")`

## Usage Examples
```claude
/update-component-params-knowledge component_type:"pipe" original_value:"200" new_value:"350" improvement_score:0.92 problem_type:"low_pressure_bottleneck"
/update-component-params-knowledge component_type:"valve" original_value:"closed" new_value:"open" improvement_score:0.73
```