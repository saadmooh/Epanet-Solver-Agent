# MCP System Configuration

## Purpose
This file defines system-wide configuration, TOON format specification, and MCP context management rules.

## Sub-File Index
This is a root configuration file with no sub-files.
References:
- Master Agent: `.claude/agents/master_agent.md`
- All Skills: `.claude/skills/`

---

## TOON Format Specification

TOON (Tabular Object Oriented Notation) is a lightweight structured format for agent communication.

### Structure Rules
```
# Single value
key: value

# Array with structure
collection[count]{field1,field2,field3}:
  value1,value2,value3
  value1,value2,value3

# Multi-line text
description: |
  Line 1
  Line 2
  Line 3
```

### Example: Problem List
```
problems_found[3]{id,title,severity,description}:
  PBL1,Low pressure,8,Red zone in east
  PBL2,High velocity,6,Yellow pipe section
  PBL3,Dead end,4,Blue isolated area
```

---

## MCP Context Management

### Context File Location
`mcp_context.toon` at project root

### Standard Fields
```
active_group: <cluster_id>
original_map: original/visualization.png
diagnostic_report: diagnostic_report.toon
current_before_map: clusters/<group>/visualization_before.png
current_after_map: clusters/<group>/visualization_after.png
last_solution: clusters/<group>/solution_proposal.toon
last_evaluation: clusters/<group>/evaluation.toon
attempt: <number>
status: <idle|diagnosing|solving|evaluating|finalizing>
knowledge_updated: <timestamp>
```

### Context Update Rules
1. **Master Agent** updates context after each command
2. **Sub-Agents** read context but never write directly
3. **Status values:**
   - `idle` - Waiting for command
   - `diagnosing` - VisionDiagnostic running
   - `solving` - VisionSolution running
   - `evaluating` - VisionEvaluator running
   - `finalizing` - Merging solutions

---

## Directory Structure Rules

### Static Directories (Created Once)
```
.claude/
├── agents/
├── skills/
├── commands/
knowledge/
registries/
```

### Dynamic Directories (Created by Commands)
```
original/          # Created by /init
clusters/          # Created by /diagnose and /solve
  ├── PBL<N>/      # Single problem clusters
  └── PBL<N>__PBL<M>/  # Multi-problem clusters
```

### Cluster Naming Convention
- Single problem: `PBL1/`, `PBL2/`, etc.
- Multiple problems: `PBL1__PBL5/`, `PBL3__PBL7/`, etc.
- IDs come from diagnostic report

---

## File Registry Management

### Registry File
`registries/files_registry.json`

### Registry Structure
```json
{
  "original": {
    "network.inp": "path/to/file",
    "visualization.png": "path/to/image",
    "created": "2025-11-20T19:30:00"
  },
  "clusters": {
    "PBL1__PBL5": {
      "created": "2025-11-20T19:35:00",
      "status": "accepted",
      "files": ["network.inp", "visualization_before.png", ...]
    }
  }
}
```

---

## Visual Analysis Standards

### Image Requirements
- **Format:** PNG or JPEG
- **Minimum resolution:** 1920x1080
- **Color coding:** Red=critical, Orange=warning, Yellow=attention, Green=normal

### Visual Analysis Triggers
1. **Initial diagnosis:** Analyze original/visualization.png
2. **Before solution:** Analyze current state
3. **After solution:** Analyze modified network
4. **Comparison:** Side-by-side before/after

---

## Knowledge Base Update Rules

### When to Update
- After every `ACCEPT` decision from VisionEvaluator
- Never after `REJECT` or `REFINE`

### What to Update
1. **common_problems.toon:** Add solution pattern
2. **component_params.toon:** Record successful parameter ranges
3. Update success rates and best practices

### Update Format
```
problem_id: PBL1
occurrences: 5
success_rate: 0.94
best_fixes: |
  Increase main supply diameter 200→350mm
  Open supporting valves
last_updated: 2025-11-20
```

---

## Error Handling

### File Not Found
- Check mcp_context.toon for correct path
- Check files_registry.json for file location
- Report missing file to user

### Invalid TOON Format
- Log parsing error
- Show line number and issue
- Request manual correction

### Sub-Agent Failure
- Log failure in mcp_context.toon
- Notify master agent
- Provide recovery suggestions

---

## Token Optimization

### Context Loading Strategy
1. Always load: mcp_context.toon (small)
2. Load on demand: Specific cluster files
3. Summarize: Other cluster files when needed
4. Reference only: Large INP files

### TOON vs JSON
TOON is 30-50% smaller than JSON for tabular data.
Use TOON for all inter-agent communication.
```

---
