# MCP Configuration

This file defines the core configuration for the Model Context Protocol (MCP) system, including paths to key shared resources and general system settings.

## Shared Context File
- `mcp_context_file`: `mcp_context.toon`
  - **Description**: The central TOON file used by all agents for shared memory and state management. It contains dynamic information about the current analysis session, active problem groups, and paths to generated reports.

## Knowledge Base Directory
- `knowledge_base_dir`: `knowledge/`
  - **Description**: The directory containing TOON files that constitute the system's self-learning knowledge base. This includes `common_problems.toon`, `component_params.toon`, and `response_formats.toon`.

## Registries File
- `files_registry_file`: `registries/files_registry.json`
  - **Description**: A JSON file that maintains a record of all generated files within the system, including their types, creation timestamps, and associated problem clusters. This helps in tracking and managing outputs.

## Directory Structure
- `original_dir`: `original/`
  - **Description**: Stores the initial input files (e.g., `network.inp`, `visualization.png`, `analysis.json`) provided at the start of an analysis session.
- `clusters_dir`: `clusters/`
  - **Description**: A dynamic directory where sub-directories are created for each problem cluster (e.g., `clusters/PBL1/`, `clusters/PBL1__PBL5/`). Each cluster directory contains its specific diagnostic reports, solution proposals, evaluations, and modified network files.

## Agent Configuration
- [Master Agent](agents/master_agent.md)
- [VisionDiagnostic Suba_Agent](agents/sub_agents/vision_diagnostic.md)
- [VisionSolution Suba_Agent](agents/sub_agents/vision_solution.md)
- [VisionEvaluator Suba_Agent](agents/sub_agents/vision_evaluator.md)

## Skill Configuration
- [Visual Analyze Skill](skills/visual_analyze.md)
- [Query Network Data Skill](skills/query_network_data.md)
- [Apply Edits Skill](skills/apply_edits.md)
- [TOON Parser Skill](skills/toon_parser.md)

## Command Configuration
- [Init Command](commands/init.md)
- [Diagnose Command](commands/diagnose.md)
- [Solve Command](commands/solve.md)
- [Evaluate Command](commands/evaluate.md)
- [Focus Command](commands/focus.md)
- [Status Command](commands/status.md)
- [Finalize Command](commands/finalize.md)
- [Analyze Network Command](commands/analyze_network.md)
- [Get Network Info Command](commands/get_network_info.md)
- [Get Analysis Results Command](commands/get_analysis_results.md)
- [Get Modifications Command](commands/get_modifications.md)
- [Get Image Command](commands/get_image.md)
- [Update Registry Command](commands/update_registry.md)
- [Publish System Command](commands/publish_system.md)

## TOON Templates (Conceptual - actual templates are within skill/agent logic)
- `diagnostic_report_template`: Defines the structure for `diagnostic_report.toon`.
- `solution_proposal_template`: Defines the structure for `solution_proposal.toon`.
- `evaluation_template`: Defines the structure for `evaluation.toon`.

This configuration ensures that all components of the MCP system can locate and interact with each other and with shared data resources consistently.