# /finalize Command

## Purpose
Finalizes the water network analysis by merging all accepted solutions into a single `network_final.inp` file. This command marks the completion of the analysis for all active problem clusters.

## Usage
`/finalize`

## Parameters
None.

## Workflow (Master Agent)
1. **Check All Clusters**: Verifies that all identified problem clusters have been either `ACCEPTED` or explicitly `REJECTED` (or marked as `IGNORED`). The system should not finalize if there are pending `solving` or `evaluating` clusters.
2. **Aggregate Accepted Modifications**: Gathers all `modifications` from `solution_proposal.toon` files associated with `ACCEPTED` evaluations.
3. **Apply All Modifications**: Uses the `ApplyEdits` skill to apply all aggregated modifications to the `original/network.inp` file.
4. **Generate Final INP**: Saves the resulting network as `network_final.inp` in the project root.
5. **Generate Final Visualization (Optional)**: Creates a final visualization of `network_final.inp`.
6. **Update MCP Context**: Sets `mcp_context.toon` status to `finalized`.
7. **Report Status**: Confirms finalization to the user and provides the path to `network_final.inp`.

## Example
`/finalize`