# /focus Command

## Purpose
Performs a deep visual and numerical inspection of a specific area, pipe, or node within the water network. This command directly utilizes the `VisualAnalyze` and potentially `QueryNetworkData` skills.

## Usage
`/focus <target_type>=<target_id>`

## Parameters
- `<target_type>`: (string) The type of network component to focus on. Valid values: `area`, `pipe`, `node`.
- `<target_id>`: (string) The identifier of the specific component (e.g., `east_zone`, `PIPE-101`, `J55`).

## Workflow (Master Agent)
1. **Parse Parameters**: Extracts `target_type` and `target_id`.
2. **Invoke VisualAnalyze**: Calls the `VisualAnalyze` skill with `analysis_type: deep_inspection` and `focus_area: <target_type>=<target_id>`.
3. **(Optional) Invoke QueryNetworkData**: If numerical data is relevant for the focused component, the Master Agent might also call `QueryNetworkData`.
4. **Aggregate Results**: Combines the visual observations and numerical data.
5. **Report Results**: Presents the detailed inspection report to the user.

## Example
`/focus pipe=PIPE-101`
`/focus area=east_zone`