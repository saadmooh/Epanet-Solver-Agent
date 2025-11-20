# Command: write-diagnostic-report
## Purpose
Writes a diagnostic report to a file and registers its path in files_registry.json.

## Parameters
- `filename` (string, required): The unique identifier for the file associated with the report.
- `content` (string, required): The content of the diagnostic report.
- `report_path` (string, optional): The specific path to write the report file. If not provided, a default path will be generated.

## Backend Function
`python_function:registries.registry_manager.write_diagnostic_report(filename="{{filename}}", content="{{content}}", report_path="{{report_path}}")`

## Usage Examples
```claude
/write-diagnostic-report filename:"PBL1__PBL5" content:"Detected high pressure in node Z." report_path:"clusters/PBL1__PBL5/report.txt"
```