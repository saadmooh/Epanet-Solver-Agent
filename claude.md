```markdown
# Vision-First Water Network Analysis MCP System

## System Overview
This is a Model Context Protocol (MCP) system for analyzing and optimizing water distribution networks using vision-first AI analysis, problem clustering, and self-learning capabilities.

## Core Principles
- **Vision-First:** All diagnostics start with visual map analysis
- **Cluster-Based:** Problems are grouped and solved in clusters
- **TOON Format:** Lightweight structured data format for all communication
- **Self-Learning:** Knowledge base updates automatically from successes
- **MCP Context:** Shared memory across all agents via mcp_context.toon

## System Architecture Index

### 1. Configuration & Setup
**READ FIRST:** `.claude/mcp_config.md`
- System-wide settings
- TOON format specification
- MCP context management
- File registry management

### 2. Master Agent (Coordinator)
**MAIN ENTRY POINT:** `.claude/agents/master_agent.md`
- Command routing
- Sub-agent coordination
- Context management
- Knowledge base updates

### 3. Sub-Agents (Specialized Workers)
**DIRECTORY:** `.claude/agents/sub_agents/`
- `vision_diagnostic.md` - Visual diagnosis & clustering
- `vision_solution.md` - Cluster-specific solutions
- `vision_evaluator.md` - Before/after evaluation

### 4. Skills (Reusable Tools)
**DIRECTORY:** `.claude/skills/`
- `visual_analyze.md` - AI image analysis (MANDATORY)
- `query_network_data.md` - Extract network data
- `apply_edits.md` - Modify INP files
- `toon_parser.md` - Read/write TOON format

### 5. Slash Commands (User Interface)
**DIRECTORY:** `.claude/commands/`
- `init.md` - Initialize new project
- `diagnose.md` - Start visual diagnosis
- `solve.md` - Generate solution for cluster
- `evaluate.md` - Evaluate solution
- `focus.md` - Deep inspection
- `status.md` - Show current state
- `finalize.md` - Merge accepted solutions

### 6. Knowledge Base (Self-Learning)
**DIRECTORY:** `knowledge/`
- `common_problems.toon` - Problem patterns & solutions
- `component_params.toon` - Component specifications
- `response_formats.toon` - Output templates

### 7. Active Project Data
**DIRECTORIES:**
- `original/` - Initial network state
- `clusters/` - Problem cluster workspaces (dynamic)
- `registries/` - File tracking
- `mcp_context.toon` - Shared memory

## Quick Start
1. Read `.claude/mcp_config.md` to understand the system
2. Use `/init ` to start a new analysis
3. Use `/diagnose` to identify problems
4. Use `/solve ` to fix problems
5. Use `/evaluate ` to verify fixes
6. Use `/finalize` to create final network

## File Reading Priority
When Claude Code needs information:
1. Check `mcp_context.toon` for current state
2. Check relevant command file in `.claude/commands/`
3. Check master agent for coordination logic
4. Check specific sub-agent for specialized logic
5. Check skills for tool capabilities
6. Check knowledge base for learned patterns

## Current Workflow State
- Active cluster: [See mcp_context.toon]
- Current phase: [See mcp_context.toon]
- Attempt number: [See mcp_context.toon]
```
