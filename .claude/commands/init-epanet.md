# Command: init-epanet
## Purpose
Fully automatic one-click bootstrap for any EPANET project.
Accepts a public URL to an .inp file (or uses attached file if no URL).
Creates original/ folder, runs full analysis + visualization, initializes MCP context, and immediately starts VisionDiagnostic Agent.

## Parameters
- `url` (string, optional): Direct URL to the .inp file

## Backend Functions (called via dedicated slash commands)
- /analyze-network
- /detect-communities  
- /create-visualization
- /trigger-diagnostic

## Usage Examples
```claude
/init-epanet url:"https://example.com/network.inp"
/init-epanet
Internal Execution Flow (Master Agent only)
textYou received /init-epanet

Execute these slash commands in exact order:

1. /comprehensive-analysis title:"Original Network – Vision-First Baseline"
2. /register-file filename:"network.inp" inp_path:"original/network.inp" image_path:"original/visualization.png" status:"initialized"
5. Create mcp_context.toon with:
   active_file: original/network.inp
   original_map: original/visualization.png
   status: diagnosing
   step: vision_diagnostic_running

6. /trigger-diagnostic

Reply to user:
Project initialized & Vision-First diagnosis started!
Baseline map → original/visualization.png
[Image shown here]
Detected X problems → Y clusters created (PBL1/, PBL1__PBL5/, etc.)
Next: /solve PBL1__PBL5