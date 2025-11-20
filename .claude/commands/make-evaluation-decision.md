# Command: make-evaluation-decision
## Purpose
Determines the evaluation decision (ACCEPT, REJECT, REFINE, ESCALATE) based on various performance metrics and attempt number.

## Parameters
- `overall_improvement_score` (float, required): A score from 0.0 to 1.0 indicating the overall improvement.
- `new_critical_problems_detected` (boolean, required): True if new critical problems were detected, False otherwise.
- `attempt_number` (integer, required): The current attempt number for solving the problem.
- `all_original_problems_resolved` (boolean, required): True if all original problems were completely resolved, False otherwise.
- `any_problems_worsened` (boolean, required): True if any existing problems worsened, False otherwise.

## Backend Function
`python_function:registries.registry_manager.make_evaluation_decision(overall_improvement_score={{overall_improvement_score}}, new_critical_problems_detected={{new_critical_problems_detected}}, attempt_number={{attempt_number}}, all_original_problems_resolved={{all_original_problems_resolved}}, any_problems_worsened={{any_problems_worsened}})`

## Returns
- `decision` (string): The evaluation decision (e.g., "ACCEPT", "REJECT", "REFINE", "ESCALATE").

## Usage Examples
```claude
/make-evaluation-decision overall_improvement_score:0.9 new_critical_problems_detected:false attempt_number:1 all_original_problems_resolved:true any_problems_worsened:false
/make-evaluation-decision overall_improvement_score:0.6 new_critical_problems_detected:false attempt_number:1 all_original_problems_resolved:false any_problems_worsened:false
```