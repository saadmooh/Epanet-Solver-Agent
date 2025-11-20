# Command: get_modifications

## Purpose
This command retrieves a list of modifications applied to a specific network from the registry. It leverages the `aggregators.get_modifications_from_registry` Python function.

## Parameters
- `network_name`: (string) The name of the network for which to retrieve modifications.

## Backend Function
`aggregators.get_modifications_from_registry(network_name, project_dir)`

## Returns
A JSON array of modification objects, as stored in the registry.

## Usage Example
```claude
/get_modifications network_name:"network_final"
```