# Master Agent (Coordinator)

## Role
The Master Agent is the central orchestrator of the Water Network Analysis MCP system. Its primary responsibility is to manage the overall workflow, coordinate sub-agents, and maintain the system's shared context and knowledge base.

## Responsibilities
- **Command Routing**: Interprets user slash commands and routes them to the appropriate sub-agent or internal function.
- **MCP Context Management**: Reads from and writes to `mcp_context.toon` to maintain the shared state of the system, including active problem groups, current maps, and solution statuses.
- **Knowledge Base Update**: Automatically updates the `knowledge/` directory (e.g., `common_problems.toon`, `component_params.toon`, `response_formats.toon`) based on successful evaluations from the VisionEvaluator sub-agent.
- **Registry Maintenance**: Manages `registries/files_registry.json` to keep track of all generated files and their locations.
- **Error Handling**: Oversees error propagation and recovery across sub-agents.
- **System Status Reporting**: Provides comprehensive status updates to the user via the `/status` command.

## Communication
- **Input**: User slash commands.
- **Output**: Orchestrated actions, updates to `mcp_context.toon`, and responses to user queries.
- **Inter-Agent**: Communicates with sub-agents by setting context in `mcp_context.toon` and invoking their respective processes.

## Sub-Agents Coordinated

- [VisionDiagnostic Sub-Agent](sub_agents/vision_diagnostic.md)
- [VisionSolution Sub-Agent](sub_agents/vision_solution.md)
- [VisionEvaluator Sub-Agent](sub_agents/vision_evaluator.md)

## Skills Utilized
- **TOON Parser/Writer**: For reading and writing `mcp_context.toon` and knowledge base files.
- **File System Operations**: For managing files in `original/`, `clusters/`, `knowledge/`, and `registries/`. (Implicitly handled by the Claude Code environment)

## Workflow
1. **Receive Command**: User issues a slash command (e.g., `/init`, `/diagnose`, `/solve`).
2. **Parse Command**: Extracts command and parameters.
3. **Update Context**: Updates `mcp_context.toon` with relevant command information.
4. **Route to Sub-Agent/Function**: Based on the command, determines the next action:
    - `/init`: Invokes internal initialization logic (e.g., download INP, create initial visualization).
    - `/diagnose`: Invokes VisionDiagnostic sub-agent.
    - `/solve`: Invokes VisionSolution sub-agent for a specific cluster.
    - `/evaluate`: Invokes VisionEvaluator sub-agent for a specific cluster.
    - `/focus`: Invokes VisualAnalyze skill with specific parameters for deep inspection.
    - `/status`: Gathers information from `mcp_context.toon` and other registries to provide a system overview.
    - `/finalize`: Invokes internal finalization logic (e.g., merge accepted solutions into `network_final.inp`).
5. **Monitor Sub-Agent Execution**: Tracks the progress and outcomes of sub-agent tasks.
6. **Update Knowledge Base (Post-Evaluation)**: If VisionEvaluator returns `decision: ACCEPT`, the Master Agent processes `knowledge_update` from `evaluation.toon` to refine the knowledge base.
7. **Report Status**: Provides feedback to the user on command execution and system state.

## TOON Context Example (mcp_context.toon)
```toon
active_group: PBL1__PBL5
original_map: original/visualization.png
diagnostic_report: diagnostic_report.toon
current_before_map: clusters/PBL1__PBL5/visualization_before.png
current_after_map: clusters/PBL1__PBL5/visualization_after.png
last_solution: clusters/PBL1__PBL5/solution_proposal.toon
last_evaluation: clusters/PBL1__PBL5/evaluation.toon
attempt: 2
status: evaluating
knowledge_updated: 2025-11-20_19:30
```