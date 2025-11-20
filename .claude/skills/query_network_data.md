# QueryNetworkData Skill

## Purpose
This skill extracts numerical data from the water network INP file or other JSON-formatted analysis results.

## Parameters
- `query_type`: (string) Specifies the type of data to query. Examples: `pipe_properties`, `node_pressures`, `junction_demands`, `all_data`.
- `filters`: (TOON object, optional) A TOON object containing key-value pairs to filter the data. Examples:
  - `type: pipe`
  - `id: PIPE-101`
  - `min_pressure: 20`
  - `max_diameter: 300`

## Returns
Structured numerical data in TOON format, based on the query and filters.

### Example Return for `query_type: pipe_properties`, `filters: {id: PIPE-101}`
```toon
pipe_data[1]{id,length,diameter,roughness,material}:
  PIPE-101,1200,200,0.01,PVC
```

### Example Return for `query_type: node_pressures`, `filters: {min_pressure: 20}`
```toon
node_pressures[N]{id,pressure,elevation}:
  J55,22.5,120
  J78,21.8,115
```

## Backend Integration

This skill primarily leverages the `/get_network_info` and `/get_analysis_results` slash commands to retrieve numerical data.

-   **Data Retrieval**: The `query_type` and `filters` parameters are translated into appropriate calls to these slash commands. For instance:
    -   Queries for network components (e.g., pipes, junctions) and their properties will typically map to `/get_network_info`.
    -   Queries for analysis results (e.g., pressures, flows, critical nodes) will map to `/get_analysis_results`.
-   **Filtering and Formatting**: The skill is responsible for interpreting the `filters` provided by the agent, applying them to the data returned by the aggregator functions, and then formatting the final results into the specified TOON structure.

## Usage Example

**Get properties of a specific pipe:**
```claude
call QueryNetworkData(query_type: "pipe_properties", filters: {id: "PIPE-101"})
```

**Get all junctions with pressure below a threshold:**
```claude
call QueryNetworkData(query_type: "junction_pressures", filters: {max_pressure: 15})
```