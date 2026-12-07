---
name: omnispatial-cli
description: How to run the OmniSpatial spatial omics tools from the shell when the host has no MCP (pi). Read this first, before the omnispatial skill, whenever the data is spatial omics (Visium, Visium HD, Xenium, MERFISH, CosMx, Curio, Slide-seq, Stereo-seq, spatial ATAC, an h5ad with spatial coordinates).
---

# OmniSpatial from the shell

The other OmniSpatial skills (`omnispatial`, `inspect-qc`, `annotation`, `colocalization`, `domains`, `spatial-genes`, ...) are written for a host with MCP tools named `inspect`, `qc`, `annotate`, and so on. This host has no MCP. Every one of those tools is a shell command instead; read the other skills as if the tool names were these commands.

## The command

```bash
omnispatial call <tool> <file.h5ad | bundle folder> [--params '<JSON>'] --session /root/omnispatial-session
```

- `<tool>` is the tool name from the skills: `inspect`, `qc`, `plan`, `annotate`, `colocalize`, `region_summary`, `communicate`, `compare_patients`, `segment`, `domains`, `boundary`, `spatial_genes`, `view`, `note`, `report`, and the core functions `search_genes`, `lr_coverage`, `compare_groups`, `svg`, `region_geometry`. An unknown name prints the list.
- The file replaces the `dataset` argument of the tool. Give the real path (data is in `/workspace/data`). Do not pass a dataset id such as `ds1`.
- `--params` is the JSON of the tool's other arguments, with the argument names the skills use (`method`, `label_column`, `cell_mask`, `genes`, `cell_types`, `band_edges_um`, ...). The full list with types and descriptions is in `tools.json` next to this file:

  ```bash
  jq '.[] | select(.name=="domains")' /root/.agents/skills/omnispatial-cli/tools.json
  jq -r '.[].name' /root/.agents/skills/omnispatial-cli/tools.json
  ```

- Use the same `--session` folder for every call on one dataset. It is what carries labels from `annotate` and the mask from `qc` to the next call (`label_column:"markers"`, `cell_mask:"qc"`), and what `report` reads. A call without `--session` keeps nothing.
- The reply is the envelope as JSON on stdout: `summary`, `values`, **gauges** and **warnings**. Read the gauges and warnings before you write a conclusion, as the `omnispatial` skill says. Progress lines go to stderr.

## Tools that are not `call` functions

| Tool in the skills | In the shell |
|---|---|
| `env_doctor` | `omnispatial doctor` |
| `job` | `omnispatial job run`, `omnispatial job status|wait|stop|list` (see the `long-jobs` skill) |
| `search_functions`, `describe_function`, `call_function` | not available here; use the tools above |
| `view`, `get_selection` | no browser here; skip them |

## In this task

- The answer goes to the answer file named in the task instructions, in the JSON format the task asks for, not in an OmniSpatial report. Use OmniSpatial to get the numbers (take them from the replies, not from memory), then write the answer.
- A call that would take more than a few minutes: run `plan` first, and start it with `omnispatial job run --foreground ...` or wait on `omnispatial job wait <id>`; do not end your turn while it runs.
- Environments for the slower methods are already installed under `$OMNISPATIAL_HOME`; do not run `omnispatial setup` or `omnispatial clean`.
