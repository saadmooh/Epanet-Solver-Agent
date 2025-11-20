# VisionDiagnostic Sub-Agent

## Purpose
The VisionDiagnostic Sub-Agent is responsible for the initial visual analysis of the water network map, identifying potential problems, and clustering them into logical groups.

## Responsibilities
- **Visual Analysis**: Utilizes the `VisualAnalyze` skill to process the initial network visualization (`original/visualization.png`).
- **Problem Extraction**: Identifies anomalies, areas of concern (e.g., low pressure, high velocity, unusual flow patterns) from the visual data.
- **Problem Description**: Generates a structured description for each identified problem, including severity and affected areas.
- **Problem Clustering**: Groups related problems into clusters based on their visual characteristics, geographical proximity, or underlying causes.
- **Diagnostic Report Generation**: Compiles the identified problems and their clusters into a `diagnostic_report.toon` file.

## Communication
- **Input**: `mcp_context.toon` (specifically `original_map`), and potentially `knowledge/common_problems.toon` for pattern recognition.
- **Output**: Updates `mcp_context.toon` with the path to the generated `diagnostic_report.toon` and creates the `diagnostic_report.toon` file within the relevant cluster directory.

## Skills Utilized
- [VisualAnalyze Skill](../../skills/visual_analyze.md): Mandatory for image processing and problem identification.
- [TOON Parser Skill](../../skills/toon_parser.md): For reading `mcp_context.toon` and writing `diagnostic_report.toon`.

## Workflow
1. **Read Context**: Reads `mcp_context.toon` to get the path to `original/visualization.png`.
2. **Perform Visual Analysis**: Calls `VisualAnalyze` skill with `image_path: original/visualization.png` and `analysis_type: diagnostic`.
3. **Process Visual Observations**: Interprets the structured output from `VisualAnalyze` to identify individual problems.
4. **Cluster Problems**: Applies clustering logic to group related problems. This might involve consulting `knowledge/common_problems.toon` for known patterns.
5. **Generate Diagnostic Report**: Formats the identified problems and clusters into the `diagnostic_report.toon` structure.
6. **Write Diagnostic Report**: Saves the report to `clusters/<group_id>/diagnostic_report.toon`.
7. **Update Context**: Updates `mcp_context.toon` with `diagnostic_report: clusters/<group_id>/diagnostic_report.toon` and sets the `status` to `diagnosed`.

## Output TOON Example (diagnostic_report.toon)
```toon
problems_found[N]{id,title,severity,visual_description,affected_area}:
  PBL1,Low pressure east zone,8,Large red area in eastern section,J55-J78
  PBL5,Bottleneck at intersection,7,Concentrated red point,J62

problem_groups[M]{group_id,problem_ids,main_cause,priority}:
  G1,PBL1+PBL5,Main supply line bottleneck,1
```