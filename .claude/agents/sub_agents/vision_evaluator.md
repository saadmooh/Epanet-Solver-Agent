# VisionEvaluator Sub-Agent

## Purpose
The VisionEvaluator Sub-Agent assesses the effectiveness of a proposed solution by comparing before-and-after visualizations and determines whether to accept, reject, or refine the solution.

## Responsibilities
- **Visual Comparison**: Performs a before-and-after visual analysis of the network state after applying a proposed solution.
- **Problem Resolution Assessment**: Determines which problems within the target cluster have been resolved and if any new problems have been introduced.
- **Decision Making**: Based on the visual improvement and problem resolution, makes a decision: `ACCEPT`, `REJECT`, or `REFINE`.
- **Knowledge Update Formulation**: If the solution is `ACCEPTED`, formulates a `knowledge_update` entry to enrich the system's self-learning knowledge base.
- **Evaluation Report Generation**: Creates an `evaluation.toon` file summarizing the assessment and decision.

## Communication
- **Input**: `mcp_context.toon` (specifically `active_group`, `current_before_map`, `current_after_map`), and potentially `clusters/<group_id>/diagnostic_report.toon` and `clusters/<group_id>/solution_proposal.toon`.
- **Output**: Creates `clusters/<group_id>/evaluation.toon` and updates `mcp_context.toon` with `last_evaluation`, `knowledge_updated` (if accepted), and sets the `status` to `evaluated`.

## Skills Utilized
- **[VisualAnalyze Skill](../../skills/visual_analyze.md)**: Mandatory, used in `comparison_mode` to assess visual changes.
- **[TOON Parser/Writer Skill](../../skills/toon_parser_writer.md)**: For reading `mcp_context.toon` and writing `evaluation.toon`.

## Workflow
1. **Read Context**: Reads `mcp_context.toon` to get the `active_group`, `current_before_map`, and `current_after_map`.
2. **Perform Visual Comparison**: Calls `VisualAnalyze` skill with `image_path: [current_before_map, current_after_map]`, `analysis_type: comparative`, and `comparison_mode: true`.
3. **Assess Visual Improvement**: Interprets the output from `VisualAnalyze` to quantify visual improvement (e.g., reduction in problem areas).
4. **Check Problem Resolution**: Compares the initial problems (from `diagnostic_report.toon`) with the post-solution state to identify resolved and new problems.
5. **Make Decision**: Based on the assessment, decides `ACCEPT`, `REJECT`, or `REFINE`.
6. **Formulate Knowledge Update**: If `ACCEPT`, generates a `knowledge_update` string for the Master Agent to process.
7. **Generate Evaluation Report**: Structures the assessment, decision, and knowledge update into the `evaluation.toon` format.
8. **Write Evaluation Report**: Saves the report to `clusters/<group_id>/evaluation.toon`.
9. **Update Context**: Updates `mcp_context.toon` with `last_evaluation: clusters/<group_id>/evaluation.toon` and sets the `status` to `evaluated`. If `ACCEPT`, also updates `knowledge_updated` timestamp.

## Output TOON Example (evaluation.toon)
```toon
group_id: PBL1__PBL5
visual_improvement: 0.94
problems_resolved: PBL1,PBL5
new_problems: none
decision: ACCEPT
knowledge_update: |
  common_problems.toon → PBL1 → success_rate 0.94 → best_fixes: increase PIPE-101 diameter to 350mm
```