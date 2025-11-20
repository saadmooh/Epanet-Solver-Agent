# Command: get_analysis_results

## Purpose
This command queries specific analysis results for a given network from the registry. It leverages the `aggregators.get_analysis_results` Python function.

## Parameters
- `network_name`: (string) The name of the network for which to retrieve analysis results.
- `analysis_type`: (string, optional) The type of analysis results to retrieve (e.g., `critical_nodes`, `communities`).
- `details`: (string, optional) Further details or a specific key within the `analysis_type` results to retrieve.

## Backend Function
`aggregators.get_analysis_results(network_name, analysis_type, details, project_dir)`

## Returns
A JSON object containing the requested analysis results.

## Usage Example
```claude
/get_analysis_results network_name:"network_final" analysis_type:"critical_nodes"
/get_analysis_results network_name:"network_final" analysis_type:"critical_nodes" details:"betweenness"
```