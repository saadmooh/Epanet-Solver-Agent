# VisionSolution Sub-Agent

## Purpose
The VisionSolution Sub-Agent is responsible for generating potential solutions for a specific problem cluster based on visual diagnostics and existing knowledge.

## Responsibilities
- **Solution Generation**: Proposes modifications to the network (e.g., pipe diameter changes, valve adjustments) to address the problems within a target cluster.
- **Contextual Awareness**: Considers the summary of other problem clusters to avoid creating new issues or conflicting with other solutions.
- **Knowledge Integration**: Utilizes the `knowledge/` base to inform solution strategies and best practices.
- **Modification Proposal**: Formulates proposed changes in a structured `modifications.toon` format.
- **Solution Proposal Generation**: Creates a `solution_proposal.toon` file detailing the proposed modifications.

## Communication
- **Input**: `mcp_context.toon` (specifically `active_group`, `diagnostic_report`), `knowledge/` files, and potentially `clusters/<group_id>/diagnostic_report.toon`.
- **Output**: Creates `clusters/<group_id>/solution_proposal.toon` and updates `mcp_context.toon` with `last_solution` and sets the `status` to `solution_proposed`.

## Skills Utilized
- **[VisualAnalyze Skill](../../skills/visual_analyze.md)**: Mandatory for understanding the visual context of the problem and potential impacts of solutions.
- **[QueryNetworkData Skill](../../skills/query_network_data.md)**: Optional, for extracting specific numerical data from the INP file to inform solution parameters.
- **[TOON Parser/Writer Skill](../../skills/toon_parser_writer.md)**: For reading `mcp_context.toon`, `diagnostic_report.toon`, `knowledge/` files, and writing `solution_proposal.toon`.

## Workflow
1. **Read Context**: Reads `mcp_context.toon` to identify the `active_group` and access the `diagnostic_report.toon` for that group.
2. **Gather Information**: Reads the `diagnostic_report.toon` for the `active_group` and a summary of other clusters (potentially from `mcp_context.toon` or by querying the Master Agent).
3. **Consult Knowledge Base**: Accesses `knowledge/common_problems.toon` and `knowledge/component_params.toon` to find relevant solution patterns or component specifications.
4. **Generate Modifications**: Based on the problem description, visual analysis (via `VisualAnalyze`), and knowledge base, proposes specific network modifications.
5. **Formulate Solution Proposal**: Structures the proposed modifications into the `solution_proposal.toon` format.
6. **Write Solution Proposal**: Saves the proposal to `clusters/<group_id>/solution_proposal.toon`.
7. **Update Context**: Updates `mcp_context.toon` with `last_solution: clusters/<group_id>/solution_proposal.toon` and sets the `status` to `solution_proposed`.

## Output TOON Example (solution_proposal.toon)
```toon
target_group: PBL1__PBL5
context_summary: |
  Brief description of all clusters and their status
modifications[N]{type,id,attribute,old_value,new_value,reason}:
  pipe,PIPE-101,diameter,200,350,Removes main bottleneck
  pipe,PIPE-105,diameter,150,300,Supports eastern flow
  valve,VALVE-12,status,closed,open,Improves distribution
```