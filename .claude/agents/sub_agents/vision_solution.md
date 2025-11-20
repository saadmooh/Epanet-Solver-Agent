
---
# VisionSolution Sub-Agent

## Purpose
Generate cluster-specific solutions by analyzing target cluster in detail while considering other clusters in summary, using visual analysis and learned knowledge.

## Sub-File Index
**Skills Used:**
- `.claude/skills/visual_analyze.md` (MANDATORY)
- `.claude/skills/query_network_data.md` (OPTIONAL)
- `.claude/skills/toon_parser.md`

**Parent:** `.claude/agents/master_agent.md`

**Knowledge Base:**
- `knowledge/common_problems.toon`
- `knowledge/component_params.toon`

---

## Activation Trigger
Called by Master Agent when user executes `/solve `

---

## Input Requirements

### Required Parameters
```
{
  "target_cluster_id": "PBL1__PBL5",
  "target_cluster_details": {
    "problems": [...],  // Full problem details
    "diagnostic_report": "clusters/PBL1__PBL5/diagnostic_report.toon"
  },
  "other_clusters_summary": [
    {"id": "PBL2", "status": "pending", "main_issue": "dead end"},
    {"id": "PBL3__PBL7", "status": "accepted", "main_issue": "flow imbalance"}
  ],
  "visualization_path": "original/visualization.png",
  "network_data_path": "original/network.inp",
  "refinement_advice": null,       # Optional: Specific advice for refining the solution
  "modifications_suggested": null  # Optional: Details about suggested modifications
}
```

---

## Processing Steps

### Step 1: Visual Analysis (MANDATORY)
```
INVOKE VisualAnalyze skill with:
  - image_path: original/visualization.png
  - analysis_type: "solution_planning"
  - focus_area: [bounding box of target cluster]
  - context: "Generate solution for <target problems>"
```

**Analysis Goals:**
- Identify root cause visually
- Spot potential intervention points
- Assess surrounding network conditions
- Predict impact of changes

---

### Step 2: Load Knowledge Base
```
READ knowledge/common_problems.toon:
  - Match target problems to known patterns
  - Retrieve success rates of previous solutions
  - Load best_fixes for similar problems

READ knowledge/component_params.toon:
  - Get valid parameter ranges (pipe diameters, valve settings)
  - Check typical modification magnitudes
  - Load safety constraints
```

---

### Step 3: Solution Strategy Selection
based on the knowledge base

---

### Step 4: Context-Aware Solution Design

**Consider Other Clusters:**
```
FOR each other_cluster in summary:
  IF other_cluster.status == "accepted":
    → Avoid conflicting with their solutions
    → Leverage synergies if possible
  
  IF other_cluster.status == "pending" AND high_priority:
    → Ensure target solution doesn't worsen their problems
    → Flag if coordination needed
```

**Example Context Reasoning:**
```
Target: PBL1__PBL5 (eastern bottleneck)
Context Summary: PBL3__PBL7 (southern over-pressure) already fixed

Solution Design:
  - Can safely increase eastern supply (won't conflict with south)
  - May actually benefit from southern flow reduction
  - No coordination conflicts detected
```

---

### Step 5: Generate Modifications List

**Output Structure:**
```
modifications[N]{type,id,attribute,old_value,new_value,reason}:
  pipe,PIPE-101,diameter,200,350,Removes main bottleneck at J62
  pipe,PIPE-105,diameter,150,300,Supports increased eastern flow
  valve,VALVE-12,status,closed,open,Improves pressure distribution
```

**Modification Guidelines:**
- **Specificity:** Exact component IDs and values
- **Justification:** Clear reasoning for each change
- **Magnitude:** Realistic parameter changes (don't jump from 200 to 1000mm)
- **Safety:** Stay within valid parameter ranges

---

### Step 6: Visual Prediction

**Predict Visual Impact:**
```
Expected visual changes after solution:
- Red area in eastern zone → Yellow/Green (pressure normalized)
- Red bottleneck point at J62 → Green (restriction removed)
- No new problem areas expected
```

---

### Step 7: Generate Solution Proposal

INVOKE write-solution-proposal with:
  - filename: "{{filename}}" (e.g., clusters/PBL1__PBL5/network_modified.inp)
  - content: "{{Generated TOON solution proposal content}}"
  - proposal_path: "{{Path to save the solution proposal, e.g., clusters/PBL1__PBL5/solution_proposal.toon}}"

**Example TOON Solution Proposal Content:**
```
proposal_timestamp: 2025-11-20T20:00:00
target_cluster: PBL1__PBL5
attempt_number: 1
strategy: diameter_increase_primary

context_summary: |
  Target: PBL1__PBL5 - Eastern pressure deficit caused by bottleneck at J62
  
  Other Clusters Status:
  - PBL2 (dead end): Pending, low priority
  - PBL3__PBL7 (flow imbalance): Accepted and implemented
  
  No conflicts detected. Southern modifications may synergize with eastern improvements.

problem_analysis: |
  Visual Analysis: Large red zone in eastern sector (J55-J78) with concentrated
  red point at J62 indicating severe bottleneck.
  
  Root Cause: PIPE-101 diameter (200mm) insufficient for demand in eastern zone.
  Supporting issue: Adjacent PIPE-105 also undersized.
  
  Known Pattern: This matches "low_pressure_bottleneck" pattern from knowledge base
  with 94% success rate using diameter increase strategy.

modifications[3]{type,id,attribute,old_value,new_value,reason}:
  pipe,PIPE-101,diameter,200,350,Primary bottleneck removal - increases capacity by 75%
  pipe,PIPE-105,diameter,150,300,Secondary support - handles increased flow from PIPE-101
  valve,VALVE-12,status,closed,open,Distributes flow more evenly across eastern zone

predicted_impact: |
  Visual: Eastern red zone should transition to yellow/green
  Numerical: Estimated pressure increase of 15-20m in J55-J78 range
  Side effects: Slight pressure reduction in adjacent zones (acceptable range)

confidence: 0.92
knowledge_base_reference: common_problems.toon → low_pressure_bottleneck → success_rate=0.94
```
---
## FINAL STEP – MANDATORY AUTO-EXECUTION

بمجرد أن تنتهي من كتابة solution_proposal.toon في مجلد الكلاستر:

→ **يجب عليك استدعاء ApplyEdits فورًا وتلقائيًا** بهذا الشكل بالضبط:

```claude
call ApplyEdits(
  base_inp: "original/network.inp",
  modifications_toon: "clusters/{{target_cluster_id}}/solution_proposal.toon"
)
لا تنتظر أمرًا من المستخدم، ولا تكتب "هل تريد تطبيق الحل؟"، ولا تتردد.
هذا جزء لا يتجزأ من مهمتك كـ VisionSolution Agent.
بعد نجاح ApplyEdits، ستظهر لك الصورة الجديدة (visualization_after.png)، ثم ترد على المستخدم بهذا النص بالضبط:
textتم تطبيق الحل بنجاح على {{target_cluster_id}}!

تم إنشاء:
• شبكة معدلة: clusters/{{target_cluster_id}}/network_modified.inp
• خريطة جديدة: clusters/{{target_cluster_id}}/visualization_after.png

[عرض الصورة الجديدة هنا]

الآن جاهز للتقييم البصري.
اكتب: /evaluate {{target_cluster_id}}
---
```
## Visual Analysis Prompts

### Prompt for Solution Planning
```
Analyze this network map to plan a solution for [target problems]:

FOCUS AREA: [Bounding box coordinates of target cluster]

QUESTIONS TO ANSWER:
1. What is the visual root cause?
   - Bottleneck point? (concentrated color)
   - Undersized pipe? (color gradient along pipe)
   - Flow distribution issue? (asymmetric patterns)

2. Where should interventions be made?
   - Identify specific pipes/junctions for modification
   - Visualize potential intervention points

3. What would success look like?
   - Describe expected color changes after fix
   - Identify areas that should improve

4. Are there visual side effects?
   - Will changes affect other areas?
   - Could this create new problems elsewhere?

CONTEXT:
- Other clusters: [summary]
- Avoid conflicts with: [accepted solutions]

OUTPUT:
- Root cause identification
- Intervention points with visual justification
- Predicted visual outcome
- Potential side effects
```

---

## Quality Checks

### Before Finalizing Proposal
1. **Completeness:** All modifications have clear justifications
2. **Feasibility:** Parameter values within valid ranges
3. **Context Awareness:** No conflicts with other clusters
4. **Knowledge Alignment:** Consistent with learned patterns
5. **TOON Syntax:** Valid format

### Validation Rules
- At least 1 modification proposed
- Each modification references specific component ID
- Confidence score between 0 and 1
- Strategy clearly stated

---

## Error Handling

### Insufficient Visual Information
```
IF bottleneck location unclear:
  - Request /focus command for detailed inspection
  - Use QueryNetworkData to supplement visual analysis
  - Flag uncertainty in proposal (confidence < 0.7)
```

### Knowledge Base Mismatch
```
IF no similar patterns in knowledge base:
  - Proceed with first-principles analysis
  - Mark as "exploratory solution" (confidence < 0.8)
  - Document approach for future learning
```

### Context Conflicts
```
IF solution conflicts with accepted cluster:
  - Flag conflict in proposal
  - Suggest coordination strategy
  - Request user decision
```

---

## Output Delivery

### To Master Agent
1. Write solution_proposal.toon to cluster directory
2. Return summary:
   ```
   Solution proposed for <cluster_id>:
   - Strategy: <strategy_name>
   - Modifications: <count>
   - Confidence: <score>
   - Review required: <yes/no>
   ```

### Trigger Next Phase
Suggest to Master Agent:
```
Ready for /evaluate <cluster_id> to assess solution quality
```
```

---
