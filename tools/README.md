# Pilot tools

These run the experimental tasks through the darktable MCP server (darktable nightly only). Terminal-Bench tasks do not use them.

- `trace_proxy.py`: a stdio proxy in front of `darktable-mcp`. It forwards every message unchanged and records each `render` call (stack, image, metrics) to `viewer/runs/<id>/`. The agent never sees the metrics.
- `viewer/`: replay page. Serve it with `python -m http.server 8931 --directory tools/viewer` and open http://localhost:8931/.
- `make_results.py`: writes `viewer/results.html` (reference, default render, agent result).
- `run_agents.sh`: runs Claude Code headless on tasks in `experimental/tasks/`.

Register the proxy with Claude Code:

```bash
claude mcp add darktable -s user -- python <REPO>/tools/trace_proxy.py -- <darktable>/bin/darktable-mcp --core --configdir <dir> --cachedir <dir>/cache
```

The MCP config directory is locked by one process at a time, so run agents one after another.
