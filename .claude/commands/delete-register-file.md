# Command: delete-register-file
## Purpose
Deletes a file entry from files_registry.json.

## Parameters
- `filename` (string, required): The unique identifier of the file to delete.

## Backend Function
`python_function:registries.registry_manager.delete_register_file(filename="{{filename}}")`

## Usage Examples
```claude
/delete-register-file filename:"PBL1__PBL5"
```