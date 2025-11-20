# VisualAnalyze Skill

## Purpose
This skill provides AI-powered image analysis capabilities for water network visualizations. It can perform diagnostic analysis to identify problems or comparative analysis to assess changes between two images.

## Parameters
- `image_path`: (string or array of strings) The absolute path(s) to the image file(s) to analyze. If `comparison_mode` is true, this should be an array of two image paths: `[before_image_path, after_image_path]`.
- `analysis_type`: (string) The type of analysis to perform. Valid values: `diagnostic`, `comparative`, `deep_inspection`.
- `comparison_mode`: (boolean, optional) If true, the skill performs a comparison between two images. Requires `image_path` to be an array of two paths. Defaults to `false`.
- `focus_area`: (string, optional) Used with `analysis_type: deep_inspection`. Specifies a particular area, pipe, or node to focus the visual analysis on (e.g., `pipe=PIPE-101`, `area=east_zone`).

## Returns
Structured visual observations in TOON format, varying based on `analysis_type`:

### For `analysis_type: diagnostic`
```toon
visual_observations[N]{type,location,severity,description,suggested_problem_ids}:
  low_pressure_zone,J55-J78,8,Large red area indicating low pressure,PBL1
  bottleneck,J62,7,Constricted flow at intersection,PBL5
```

### For `analysis_type: comparative`
```toon
visual_comparison:
  overall_improvement: 0.94
  resolved_areas[N]{location,description}:
    J55-J78,Low pressure resolved
    J62,Bottleneck alleviated
  new_issues[N]{location,description}:
    none
```

### For `analysis_type: deep_inspection`
```toon
deep_inspection_report:
  focus_target: pipe=PIPE-101
  visual_details: |
    High-resolution analysis of PIPE-101 shows minor corrosion and a slight reduction in diameter near junction J10.
  numerical_anomalies[N]{parameter,value,expected_range,deviation}:
    flow_rate,120 l/s,150-200 l/s,-30 l/s
```

## Backend Integration

This skill interacts with the Python backend primarily for image retrieval and potentially for storing processed visual observations.

-   **Image Retrieval**: The `image_path` parameter, when provided, is expected to be a valid path to an image file. In a typical workflow, this path would be obtained by calling the `/get_image` slash command.
-   **AI Analysis**: The core AI-powered image analysis (diagnostic, comparative, deep inspection) is assumed to be performed by an external vision model or a dedicated internal module not explicitly detailed in `functions.py` or `aggregators.py`. This external component processes the image(s) and generates structured observations.
-   **Output Formatting**: The raw output from the AI analysis is then formatted into the specified TOON structure before being returned by the skill.

## Usage Example

**Diagnostic Analysis:**
```claude
call VisualAnalyze(image_path: "original/visualization.png", analysis_type: "diagnostic")
```

**Comparative Analysis:**
```claude
call VisualAnalyze(image_path: ["clusters/PBL1__PBL5/visualization_before.png", "clusters/PBL1__PBL5/visualization_after.png"], analysis_type: "comparative", comparison_mode: true)
```

**Deep Inspection:**
```claude
call VisualAnalyze(image_path: "original/visualization.png", analysis_type: "deep_inspection", focus_area: "pipe=PIPE-101")
```