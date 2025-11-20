# Command: comprehensive-analysis

## Purpose
One-click command that runs the full baseline analysis:
- Network topology + critical nodes
- Community detection and per-community analysis
- Generates high-quality visualization with custom title

Used automatically by /init-epanet — can also be called manually.

## Parameters
- `title` (string, optional): Title for the generated map (default: "Vision-First Baseline")

## Backend Function
`aggregators.comprehensive_analysis("original/network.inp", output_dir="original", title="{{title}}")`

## Usage Examples
```claude
/comprehensive-analysis
/comprehensive-analysis title:"My Custom Network – Full Baseline"