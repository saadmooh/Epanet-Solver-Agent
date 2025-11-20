# Command: run-python

## Purpose
The ONLY command that executes real Python code inside the Claude Projects environment.

All aggregator functions (analyze_network, detect_and_analyze_communities, create_visualization_with_title, perform_network_edits, etc.) are called exclusively through this command.

Never use bash(), epanet, pip, or any other shell command — they do not exist.

## Usage
```claude
/run-python analyze_network("original/network.inp", output_dir="original")
/run-python create_visualization_with_title("original/network.inp", title="My Title", output_path="original/visualization.png")
/run-python perform_network_edits("original/network.inp", modifications=[{"type":"pipe","id":"PIPE-101","attribute":"diameter","value":350}])
Internal Prompt (never shown to user)
textYou are running inside a real Python 3.12 REPL with full access to the aggregator module and all functions defined in the provided code.

When any step requires analysis, visualization, or edits:
→ ALWAYS use /run-python followed by the exact function call.

Examples of correct calls:
- /run-python analyze_network("original/network.inp", output_dir="original")
- /run-python detect_and_analyze_communities("original/network.inp", output_dir="original")
- /run-python create_visualization_with_title("original/network.inp", title="Original Network – Baseline", output_path="original/visualization.png")
- /run-python perform_network_edits("original/network.inp", modifications=[{"type":"pipe","id":"PIPE-101","attribute":"diameter","value":400}])

Do NOT wrap in quotes, do NOT use bash(), do NOT invent commands.
Only /run-python works.