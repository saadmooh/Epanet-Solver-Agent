# Command: write-solution-proposal
## Purpose
Writes a solution proposal to a file and registers its path in files_registry.json.

## Parameters
- `filename` (string, required): The unique identifier for the file associated with the proposal.
- `content` (string, required): The content of the solution proposal.
- `proposal_path` (string, optional): The specific path to write the proposal file. If not provided, a default path will be generated.

## Backend Function
`python_function:registries.registry_manager.write_solution_proposal(filename="{{filename}}", content="{{content}}", proposal_path="{{proposal_path}}")`

## Usage Examples
```claude
/write-solution-proposal filename:"PBL1__PBL5" content:"Propose fixing valve X and pipe Y." proposal_path:"clusters/PBL1__PBL5/solution.txt"
```