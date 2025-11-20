# VisionDiagnostic Sub-Agent

## Purpose
Perform initial visual analysis of network map, identify problems, cluster related issues, and generate diagnostic report in TOON format.

## Sub-File Index
**Skills Used:**
- `.claude/skills/visual_analyze.md` (MANDATORY)
- `.claude/skills/query_network_data.md` (OPTIONAL)
- `.claude/skills/toon_parser.md`

**Parent:** `.claude/agents/master_agent.md`

---

## Activation Trigger
Called by Master Agent when user executes `/diagnose`

---

## Input Requirements

### Required Files
1. `original/visualization.png` - Network map to analyze
2. `original/network.inp` - Network definition (optional, for context)
3. `mcp_context.toon` - System state

### Input Parameters from Master Agent
```
{
  "visualization_path": "original/visualization.png",
  "network_data_path": "original/network.inp",
  "analysis_mode": "full_diagnostic",
  "analysis_request": null,  # Optional: Specific request for detailed analysis (e.g., "Analyze pressure in zone J50-J70")
  "analysis_target": null    # Optional: Specific component or area to focus the detailed analysis on (e.g., "pipe_P1", "junction_J55")
}
```

---

## Processing Steps

### Step 1: Visual Analysis (MANDATORY)

IF analysis_request AND analysis_target:
  INVOKE VisualAnalyze skill with:
    - image_path: original/visualization.png
    - analysis_type: "deep_inspection"
    - focus_area: "{{analysis_target}}"
    - context: "{{analysis_request}}"
ELSE:
  INVOKE VisualAnalyze skill with:
    - image_path: original/visualization.png
    - analysis_type: "problem_detection"
    - focus_areas: ["pressure", "velocity", "dead_zones", "bottlenecks"]
    - color_interpretation: {
        red: "critical_issue",
        orange: "warning",
        yellow: "attention_needed",
        green: "normal"
      }
    - analysis_request: "{{analysis_request}}" # Pass through detailed analysis request
    - analysis_target: "{{analysis_target}}"   # Pass through specific analysis target

**Expected Output from VisualAnalyze:**
- List of visual anomalies with locations
- Severity indicators (color intensity)
- Affected area descriptions
- Spatial relationships between issues

---

### Step 2: Problem Extraction
Transform visual observations into structured problem list:

```
For each visual anomaly:
  1. Assign unique ID (PBL1, PBL2, ...)
  2. Classify type (low_pressure, high_velocity, dead_end, etc.)
  3. Extract severity (1-10 scale based on color intensity)
  4. Describe affected area (junction ranges, pipe IDs if visible)
  5. Note visual characteristics
```

---

### Step 3: Problem Clustering
Group related problems using spatial and causal logic:

```
Clustering Rules:
1. **Spatial Proximity:** Problems in same region → same cluster
2. **Causal Relationship:** Problem A causes Problem B → same cluster
3. **Shared Root Cause:** Multiple problems from one bottleneck → same cluster
4. **Independent Issues:** Unrelated problems → separate clusters

Example:
  PBL1 (low pressure east) + PBL5 (bottleneck at J62)
  → Same cluster: PBL1__PBL5 (bottleneck causes low pressure)
  
  PBL2 (dead end west)
  → Separate cluster: PBL2 (unrelated to eastern issues)
```

---

### Step 4: Priority Assignment
Rank clusters by:
1. **Severity:** Average severity of problems in cluster
2. **Impact Area:** Size of affected region
3. **Causal Importance:** Root cause problems ranked higher
4. **Safety Criticality:** Pressure violations prioritized

---

### Step 5: Generate Diagnostic Report

INVOKE write-diagnostic-report with:
  - filename: "{{filename}}" (e.g., original/network.inp or PBL1__PBL5/network_modified.inp)
  - content: "{{Generated TOON diagnostic report content}}"
  - report_path: "{{Path to save the diagnostic report, e.g., original/diagnostic_report.toon or clusters/PBL1__PBL5/diagnostic_report.toon}}"

**Example TOON Diagnostic Report Content:**
```
analysis_timestamp: 2025-11-20T19:30:00
original_map: original/visualization.png
total_problems_found: 5
total_clusters: 3

problems_found[5]{id,title,severity,visual_description,affected_area,type}:
  PBL1,Low pressure east zone,8,Large red area covering eastern sector,J55-J78,pressure_deficit
  PBL2,Dead end northwest,4,Small blue isolated area,J12-J15,connectivity
  PBL3,High velocity,6,Bright yellow line segment,PIPE-201,velocity_excess
  PBL5,Bottleneck at main intersection,7,Concentrated red point at junction,J62,flow_restriction
  PBL7,Pressure surplus south,5,Light orange area,J80-J95,pressure_excess

problem_clusters[3]{cluster_id,problem_ids,main_cause,priority,cluster_type}:
  PBL1__PBL5,PBL1+PBL5,Main supply line bottleneck causing eastern pressure drop,1,causal
  PBL2,PBL2,Isolated dead end section,3,spatial
  PBL3__PBL7,PBL3+PBL7,Flow imbalance from southern over-pressure,2,causal

clustering_rationale: |
  PBL1 and PBL5 are clustered together because the bottleneck at J62 (PBL5)
  is the root cause of the low pressure in the eastern zone (PBL1).
  
  PBL2 is isolated as it's a separate connectivity issue in the northwest.
  
  PBL3 and PBL7 are linked as the pressure surplus in the south (PBL7)
  is causing excessive velocity in PIPE-201 (PBL3).

recommended_solve_order[3]{priority,cluster_id,reason}:
  1,PBL1__PBL5,Highest severity and impact area
  2,PBL3__PBL7,Safety concern with high velocity
  3,PBL2,Low impact isolated issue
```

---

## Visual Analysis Prompts

### Prompt Template for VisualAnalyze Skill
```
Analyze this water distribution network map and identify all problems:

FOCUS ON:
1. Red/dark areas → Critical pressure deficits
2. Orange/yellow areas → Warning zones
3. Bright lines → High velocity pipes
4. Blue isolated areas → Dead ends or disconnected zones
5. Concentrated color points → Bottlenecks or critical nodes

FOR EACH PROBLEM FOUND:
- Describe exact visual appearance
- Estimate severity from color intensity
- Identify approximate location (junction IDs if visible)
- Note size of affected area
- Describe any patterns or relationships to nearby issues

SPATIAL ANALYSIS:
- Which problems appear to be in the same region?
- Are there visual indicators of cause-effect relationships?
- Which problems seem independent vs. related?

OUTPUT FORMAT:
Structured list with:
- Problem description
- Visual characteristics
- Estimated severity
- Location
- Potential relationships
```

---

## Quality Checks

### Before Finalizing Report
1. **Completeness:** All visual anomalies captured?
2. **Clustering Logic:** Are clusters justified by spatial/causal relationships?
3. **Priority Ranking:** Does priority order make engineering sense?
4. **TOON Syntax:** Is the output valid TOON format?

### Validation Rules
- Minimum 1 problem found (otherwise report "no issues detected")
- Each problem has unique ID
- Each cluster contains at least 1 problem
- Cluster IDs match format: `PBL<N>` or `PBL<N>__PBL<M>`

---

## Error Handling

### No Visual Anomalies Detected
```
Output diagnostic_report.toon:
total_problems_found: 0
status: healthy
message: Visual analysis shows network operating within normal parameters
```

### Ambiguous Visual Data
- Flag uncertain areas in report
- Suggest `/focus` command for detailed inspection
- Recommend numerical verification with QueryNetworkData

---

## Output Delivery

### To Master Agent
1. Write `diagnostic_report.toon` to project root
2. Return summary message:
   ```
   Diagnostic complete:
   - Problems found: X
   - Clusters formed: Y
   - Recommended solve order: [list]
   ```

### Cluster Directory Creation
Suggest to Master Agent:
```
Create directories:
  clusters/PBL1__PBL5/
  clusters/PBL2/
  clusters/PBL3__PBL7/
```

---

## Self-Learning Integration

### After Diagnostic
Do NOT update knowledge base (diagnosis is not a solution).
Knowledge updates happen only after successful evaluations.

### Reference Knowledge Base
CAN read `knowledge/common_problems.toon` to recognize familiar patterns:
```
IF visual pattern matches known problem type:
  - Include reference in report
  - Suggest known effective solutions (informational only)
```
```

---