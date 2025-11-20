# /init Command

## Purpose
Initializes the MCP system for a new water network analysis. It loads a new INP file, creates the `original/` directory with the network data and an initial visualization, and sets up the `mcp_context.toon`.

## Usage
`/init <url_to_inp_file>`

## Parameters
- `<url_to_inp_file>`: (string) The URL to the EPANET INP file that defines the water network.

## Workflow (Master Agent)
1. **Parse Command**: Extracts the URL from the command.
2. **Download INP**: Downloads the INP file from the provided URL and saves it as `original/network.inp`.
3. **Generate Initial Visualization**: Uses an internal tool (or a dedicated skill if available) to generate an initial visual representation of the network from `original/network.inp` and saves it as `original/visualization.png`.
4. **Generate Initial Analysis (Optional)**: If applicable, runs a basic analysis on the INP file and saves results as `original/analysis.json`.
5. **Initialize MCP Context**: Creates or updates `mcp_context.toon` with initial values:
   - `original_map: original/visualization.png`
   - `status: initialized`
   - Resets other relevant fields.
6. **Report Status**: Confirms successful initialization to the user.

## Example
`/init https://example.com/my_network.inp`