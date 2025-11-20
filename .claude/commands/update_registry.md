# /update_registry

## Description
Updates the central registry with a new entry or modifications.

## Parameters
- `entry`: A JSON string representing the registry entry to add or update. This should be a dictionary containing at least a "filename" key.
- `action`: (Optional) The action to perform. Can be "add" or "update". Defaults to "add".

## Backend Function
`aggregators.update_registry(registry_path, entry, action)`

## Usage Example
```claude
/update_registry entry:'{"filename": "new_network.inp", "folder": "new_network_folder/", "status": "added"}' action:"add"
```