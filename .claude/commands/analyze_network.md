# Command: analyze_network

## Purpose
This command runs a bundled network analysis on an EPANET INP file and saves the results. It leverages the `aggregators.analyze_network` Python function.

## Parameters
- `inp_path`: (string) The absolute path to the EPANET INP file to analyze.
- `output_dir`: (string, optional) The directory where analysis results (e.g., `network_analysis.json`) will be saved. Defaults to the current working directory.
- `method`: (string, optional) The method to use for identifying critical nodes. Defaults to `betweenness`.
- `top_n`: (integer, optional) The number of top critical nodes to identify. Defaults to `10`.

## Backend Function
`aggregators.analyze_network(inp_path, verbose=True, output_dir, method, top_n)`

## Returns
A JSON object containing the analysis results, as returned by `aggregators.analyze_network`.

## Usage Example
```claude
/analyze_network inp_path:"original/network.inp" output_dir:"analysis_results" method:"degree" top_n:5
```