# Command: register-file
## Purpose
Add or update a file entry in files_registry.json (central registry).

## Parameters
- `filename` (string, required): The unique identifier for the file.
- `inp_path` (string, optional): Path to the INP file.
- `image_path` (string, optional): Path to the visualization image file.
- `diagnostic_report` (string, optional): Path to the diagnostic report file.
- `solution_proposal` (string, optional): Path to the solution proposal file.
- `status` (string, optional): Current status of the file (e.g., "initialized", "diagnosing", "accepted").

## Backend Function
`python_function:registries.register_file_function.register_file(filename="{{filename}}", inp_path="{{inp_path}}", image_path="{{image_path}}", diagnostic_report="{{diagnostic_report}}", solution_proposal="{{solution_proposal}}", status="{{status}}")`

## Usage Examples
```claude
/register-file filename:"PBL1__PBL5" inp_path:"clusters/PBL1__PBL5/network_modified.inp" image_path:"clusters/PBL1__PBL5/visualization_after.png" diagnostic_report:"clusters/PBL1__PBL5/diagnostic_report.toon" solution_proposal:"clusters/PBL1__PBL5/solution_proposal.toon" status:"accepted"
/register-file filename:"original/network.inp" inp_path:"original/network.inp" image_path:"original/visualization.png" status:"initialized"
```