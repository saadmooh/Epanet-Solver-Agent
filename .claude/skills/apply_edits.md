# Skill: ApplyEdits

## Purpose
Applies a solution to the **latest active network** (never original after first step).

Automatically reads the current active file from registry → applies modifications → creates new version + visualization.

## Parameters
- `modifications_toon`: (string) Path to solution_proposal.toon (e.g., "clusters/PBL1__PBL5/solution_proposal.toon")

## Dynamic Logic (MANDATORY)

Read registries/files_registry.json
Get value of "active_file" → this is the current base INP (could be original or any modified version)
Use that file as base_inp
Apply modifications from TOON
Save as new network_modified.inp in cluster folder
Run comprehensive_analysis on the new file
Update registry: set new file as active_file

text## Backend Function
`aggregators.apply_solution_and_visualize(modifications_toon="{{modifications_toon}}", output_dir="{{cluster_folder}}")`

## Usage (VisionSolution calls it like this)
```claude
call ApplyEdits(modifications_toon: "clusters/{{current_cluster}}/solution_proposal.toon")