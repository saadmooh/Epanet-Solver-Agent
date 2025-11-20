# ApplyEdits Skill

## Purpose
This skill applies a set of specified modifications to a base INP file and generates a new visualization of the modified network.

## Parameters
- `base_inp`: (string) The absolute path to the base INP file to which modifications will be applied.
- `modifications_toon`: (string) The absolute path to a TOON file containing the modifications to apply. This file should follow the `solution_proposal.toon` format (specifically the `modifications` array).

## Returns
Structured information about the applied edits and the new visualization.

```toon
applied_edits_report:
  modified_inp_path: clusters/PBL1__PBL5/network_modified.inp
  new_visualization_path: clusters/PBL1__PBL5/visualization_after.png
  successful_modifications[N]{type,id,attribute,new_value}:
    pipe,PIPE-101,diameter,350
    pipe,PIPE-105,diameter,300
    valve,VALVE-12,status,open
  failed_modifications[N]{type,id,attribute,reason}:
    none
```

## Backend Integration

This skill is crucial for applying proposed solutions and generating new network states. It will interact with the Python backend as follows:

-   **Modification Application**: The skill will parse the `modifications_toon` file to extract the proposed changes. These changes will then be applied to the `base_inp` file using functionalities provided by the `SimulationLayer` in `functions.py` (e.g., methods to modify network elements within an EPANET model).
-   **Simulation & Visualization**: After applying the modifications, the skill will call the `/analyze_network` slash command to run a new EPANET simulation on the modified network and generate updated analysis results and visualizations. The `output_dir` parameter of `/analyze_network` will be used to specify where the new INP and visualization files should be saved.
-   **Registry Update**: The skill will call the `/update_registry` slash command to record the path to the new modified INP file and the new visualization image, ensuring the system\'s registry is up-to-date. The `entry` parameter will be a JSON string containing details like `filename`, `folder`, `analysis_file`, `communities_file`, `image`, `created_at`, `status`, `parent`, `modifications`, and `evaluation_status`.

## Usage Example

**Apply proposed solution to an INP file:**
```claude
call ApplyEdits(base_inp: "original/network.inp", modifications_toon: "clusters/PBL1__PBL5/solution_proposal.toon")
```