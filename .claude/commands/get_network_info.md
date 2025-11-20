# Command: get_network_info

## Purpose
This command queries information about a specific network from the registry and its underlying data. It leverages the `aggregators.get_network_info` Python function.

## Parameters
- `network_name`: (string) The name of the network to query.
- `section`: (string, optional) A specific section of the network data to retrieve (e.g., `JUNCTIONS`, `PIPES`).
- `component_id`: (string, optional) The ID of a specific component (e.g., `J101`, `PIPE-101`) to retrieve information for.

## Backend Function
`aggregators.get_network_info(network_name, section, component_id, project_dir)`

## Returns
A JSON object containing the requested network information.

## Usage Example
```claude
/get_network_info network_name:"network_final" section:"JUNCTIONS"
/get_network_info network_name:"network_final" component_id:"PIPE-101"
```