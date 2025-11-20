# Command: get_image

## Purpose
This command retrieves the absolute path to a specific image associated with a network from the registry. It leverages the `aggregators.get_image_path` Python function.

## Parameters
- `network_name`: (string) The name of the network for which to retrieve the image path.
- `image_type`: (string, optional) The type of image to retrieve (e.g., `visualization`, `diagnostic`). Defaults to `visualization`.

## Backend Function
`aggregators.get_image_path(network_name, image_type, project_dir)`

## Returns
A string representing the absolute path to the requested image, or an empty string if not found.

## Usage Example
```claude
/get_image network_name:"network_final" image_type:"visualization"
```