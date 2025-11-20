
# VisionEvaluator Sub-Agent

## Purpose
Compare before/after network visualizations, assess solution quality, make ACCEPT/REJECT/REFINE decision, and update knowledge base on success.

## Sub-File Index
**Skills Used:**
- `.claude/skills/visual_analyze.md` (MANDATORY - comparison mode)
- `.claude/skills/query_network_data.md` (OPTIONAL)
- `.claude/skills/toon_parser.md`

**Parent:** `.claude/agents/master_agent.md`

**Knowledge Base (Write Access):**
- `knowledge/common_problems.toon`
- `knowledge/component_params.toon`

---

## Activation Trigger
Called by Master Agent when user executes `/evaluate `

---

## Input Requirements

### Required Files
```
{
  "cluster_id": "PBL1__PBL5",
  "before_image": "clusters/PBL1__PBL5/visualization_before.png",
  "after_image": "clusters/PBL1__PBL5/visualization_after.png",
  "solution_proposal": "clusters/PBL1__PBL5/solution_proposal.toon",
  "diagnostic_report": "diagnostic_report.toon",
  "attempt_number": 1
}
```

---

## Processing Steps

### Step 1: Visual Comparison (MANDATORY)
```
INVOKE VisualAnalyze skill with:
  - image_paths: [before_image, after_image]
  - analysis_type: "before_after_comparison"
  - focus_areas: [target problem locations]
  - comparison_mode: true
```


2. **Spatial Analysis:**
   - Did problem area shrink?
   - Did problem intensity decrease?
   - Any new problem areas appeared?

3. **Overall Assessment:**
   - Net improvement score (0-1)
   - Problem resolution percentage
   - New issues count

---

### Step 2: Problem-by-Problem Verification

**For Each Problem in Target Cluster:**
```
problem_id: PBL1
before_state: Red zone covering J55-J78
after_state: Yellow-green zone, significant improvement
resolution_status: RESOLVED

problem_id: PBL5
before_state: Concentrated red point at J62
after_state: Green, bottleneck eliminated
resolution_status: RESOLVED
```

**Resolution Categories:**
- `RESOLVED` - Problem completely fixed
- `IMPROVED` - Problem reduced but not eliminated
- `UNCHANGED` - No change
- `WORSENED` - Problem got worse

---

### Step 3: New Problems Detection

**Scan Entire Map for New Issues:**
```
IF new Problems appear:
  - Identify location
  - Estimate severity
  - Classify as side effect or unrelated
  
Example:
new_problems[1]{id,location,severity,description,likely_cause}:
  NEW1,J90-J95,5,Orange area appeared in south,Side effect of increased flow
```

---

### Step 4: Numerical Verification (Optional)

**If Visual Results Are Ambiguous:**
```
INVOKE QueryNetworkData skill:
  - Compare pressure values at key junctions
  - Compare velocity values in modified pipes
  - Verify modifications were applied correctly
```

---

### Step 5: Decision Logic

**Decision Matrix:**
```
IF all_problems_resolved AND no_new_critical_problems:
  decision = ACCEPT
  
ELSE IF significant_improvement (>70%) AND new_problems_acceptable:
  decision = ACCEPT
  
ELSE IF partial_improvement (40-70%) AND attempt_number < 3:
  decision = REFINE
  
ELSE IF no_improvement OR critical_new_problems:
  decision = REJECT
  
ELSE IF attempt_number >= 3:
  decision = ESCALATE  # Requires human review
```


---

### Step 6: Knowledge Update (ONLY if ACCEPT)

INVOKE update-common-problems-knowledge with:
  - problem_type: "{{problem_type}}"
  - resolved: true
  - solution_approach: "{{solution_approach}}"
  - improvement_score: {{improvement_score}}

INVOKE update-component-params-knowledge with:
  - component_type: "{{component_type}}"
  - original_value: "{{original_value}}"
  - new_value: "{{new_value}}"
  - improvement_score: {{improvement_score}}
  - problem_type: "{{problem_type}}"

**Example Knowledge Update:**

---

### Step 7: Generate Evaluation Report

IF decision == "REJECT":
  INVOKE handle-rejected-solution with:
    - filename: "{{cluster_id}}"
    - rejection_reason: "{{decision_rationale}}"
    - detailed_analysis_request: "{{detailed_analysis_request}}"
    - analysis_target: "{{analysis_target}}"
  INVOKE VisionDiagnostic with:
    - cluster_id: "{{cluster_id}}"
    - analysis_request: "{{detailed_analysis_request}}"
    - analysis_target: "{{analysis_target}}"
ELSE IF decision == "REFINE":
  INVOKE handle-refined-solution with:
    - filename: "{{cluster_id}}"
    - refinement_reason: "{{decision_rationale}}"
    - refinement_advice: "{{refinement_advice}}"
    - modifications_suggested: "{{modifications_suggested}}"
  INVOKE VisionSolution with:
    - cluster_id: "{{cluster_id}}"
    - refinement_advice: "{{refinement_advice}}"
    - modifications_suggested: "{{modifications_suggested}}"
ELSE:
  INVOKE update-register-file with:
    - filename: "{{cluster_id}}"
    - status: "{{decision}}"
    - evaluation_report: "clusters/{{cluster_id}}/evaluation.toon"

**Example TOON Evaluation Report Content:**
```
evaluation_timestamp: 2025-11-20T20:30:00
cluster_id: PBL1__PBL5
attempt_number: 1
evaluator: VisionEvaluator

visual_comparison: |
  BEFORE: Large red zone J55-J78, concentrated red point J62
  AFTER: Yellow-green zone J55-J78, green at J62
  
  Color Change Analysis:
  - Eastern zone: Red → Yellow/Green (85% improvement)
  - Bottleneck point: Red → Green (100% improvement)
  - Surrounding areas: Stable (no degradation)

problems_status[2]{problem_id,before_severity,after_severity,status}:
  PBL1,8,2,RESOLVED
  PBL5,7,0,RESOLVED

visual_improvement: 0.94
numerical_improvement: 0.91
overall_score: 0.93

new_problems_detected: 0
new_problems_list: none

side_effects: |
  Minor pressure reduction in adjacent zone J40-J50 (within acceptable limits)
  No critical side effects observed

decision: ACCEPT
decision_rationale: |
  Both target problems completely resolved with >90% improvement score.
  No new critical problems introduced.
  Side effects are minor and acceptable.
  Solution aligns with known best practices (knowledge base success rate: 94%).

knowledge_update: |
  UPDATE common_problems.toon:
    problem_type: low_pressure_bottleneck
    success_rate: 0.857 → 0.875
    best_fixes: Add "increase_diameter PIPE-101: 200→350mm → 0.94 improvement"
  
  UPDATE component_params.toon:
    pipe_diameter_modifications[add]:
      context: eastern_bottleneck_200mm
      successful_new_diameter: 350mm
      improvement: 0.94

recommendations: |
  Solution highly successful. Mark cluster as ACCEPTED.
  Apply modifications to final network.
  Pattern can be reused for similar future problems.

next_action: finalize_cluster
```

**If Decision = REFINE:**
```
decision: REFINE
decision_rationale: |
  Partial improvement (70%) achieved but PBL1 not fully resolved.
  PBL5 resolved successfully.
  
refinement_suggestions: |
  - Increase PIPE-101 diameter further (350 → 400mm)
  - Consider adding valve at J65 for better distribution
  - Re-evaluate after refinement

next_action: retry_solve
retry_context: |
  Keep: PIPE-105 modification (working well)
  Modify: PIPE-101 diameter increase (insufficient)
  Add: Valve adjustment for distribution
```

**If Decision = REJECT:**
```
decision: REJECT
decision_rationale: |
  No significant improvement observed (<40%).
  New critical problem created at J90 (pressure drop).
  Solution strategy ineffective for this problem type.

failure_analysis: |
  Root cause misidentified. Bottleneck not at PIPE-101 but at J58.
  Diameter increase had minimal impact.
  Created flow imbalance in southern zone.

next_action: restart_solve
recommended_approach: |
  - Re-run visual analysis with focus on J55-J65 area
  - Consider alternative strategy (topology change vs diameter)
  - Consult knowledge base for similar failure patterns
```

---

## Visual Analysis Prompts

### Prompt for Before/After Comparison
```
Compare these two network visualizations (before and after solution):

BEFORE IMAGE: [path]
AFTER IMAGE: [path]

TARGET PROBLEMS TO VERIFY:
1. [Problem description with location]
2. [Problem description with location]

COMPARISON ANALYSIS:
1. Color Changes:
   - What color was each problem area before?
   - What color is it now?
   - Rate the improvement (0-100%)

2. Spatial Changes:
   - Did problem areas shrink?
   - Did problem intensity decrease?
   - Are boundaries clearer or more diffuse?

3. New Problem Detection:
   - Scan ENTIRE map for new red/orange areas
   - Identify any regions that worsened
   - Assess if side effects are acceptable

4. Overall Assessment:
   - Net improvement score
   - Problem resolution percentage
   - Confidence in assessment

OUTPUT STRUCTURE:
- Problem-by-problem comparison
- New problems list (or "none")
- Overall improvement score (0-1)
- Visual confidence level
```

---

## Quality Checks

### Before Finalizing Evaluation
1. **Completeness:** All target problems assessed
2. **New Problems:** Entire map scanned, not just target area
3. **Decision Logic:** Follows decision matrix correctly
4. **Knowledge Update:** Only if ACCEPT decision
5. **TOON Syntax:** Valid format

### Validation Rules
- Decision must be one of: ACCEPT, REJECT, REFINE, ESCALATE
- Improvement scores between 0 and 1
- If ACCEPT: knowledge_update section required
- If REJECT/REFINE: refinement_suggestions required

---

## Error Handling

### Ambiguous Visual Results
```
IF color changes unclear OR results contradictory:
  - Use QueryNetworkData for numerical verification
  - Request additional visualization angles
  - Flag uncertainty (confidence < 0.7)
  - Suggest REFINE with more analysis
```

### Missing Before/After Images
```
IF images not found:
  - Check mcp_context.toon for correct paths
  - Verify solution was actually applied
  - Request re-generation of visualizations
  - Cannot proceed without valid comparison
```

### Knowledge Base Write Failure
```
IF cannot update knowledge base:
  - Log error in evaluation.toon
  - Proceed with ACCEPT decision
  - Flag for manual knowledge update
  - Notify Master Agent of partial success
```

---

## Output Delivery

### To Master Agent
1. Write evaluation.toon to cluster directory
2. Return decision with summary:
   ```
   Evaluation complete for <cluster_id>:
   - Decision: <ACCEPT|REJECT|REFINE|ESCALATE>
   - Overall Score: <score>
   - Problems Resolved: <count>/<total>
   - New Problems: <count>
   - Knowledge Updated: <yes/no>
   ```

### Trigger Actions
```
IF decision == ACCEPT:
  - Update cluster status to "accepted"
  - Mark for inclusion in /finalize
  - Update knowledge base
  
IF decision == REFINE:
  - Increment attempt counter
  - Prepare refined context
  - Suggest re-run /solve with refinements
  
IF decision == REJECT:
  - Mark attempt as failed
  - Reset cluster state
  - Suggest alternative approach
  
IF decision == ESCALATE:
  - Flag for human review
  - Prepare detailed report
  - Pause cluster processing
```

---

## Self-Learning Integration

### Knowledge Update Process
```python
# Pseudo-code for knowledge update
def update_knowledge_on_accept(evaluation):
    for problem in evaluation.resolved_problems:
        # Update problem statistics
        update_problem_stats(
            problem_type=problem.type,
            success=True,
            improvement=problem.improvement_score
        )
        
        # Record successful solution
        add_best_fix(
            problem_type=problem.type,
            solution=evaluation.modifications,
            improvement=problem.improvement_score
        )
    
    # Update component parameters
    for mod in evaluation.modifications:
        if mod.type == "diameter":
            record_diameter_success(
                original=mod.old_value,
                new=mod.new_value,
                improvement=evaluation.overall_score
            )
    
    # Update timestamp
    set_last_updated(current_timestamp())
```

### Learning Patterns
```
After N successful evaluations:
  - Identify recurring patterns
  - Generalize solution strategies
  - Update confidence thresholds
  - Refine decision criteria
```
```
