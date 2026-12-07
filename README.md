# Darkroom Bench

Can an agent match a photographic color grade from a terminal?

Each task gives the agent RAW photos, a graded reference and [darktable](https://www.darktable.org/), built from a fixed commit of master (5.7.0+2556, `e577330ea3`). The agent writes the grade as readable JSON; a separate verifier renders it and measures the color difference (CIEDE2000) against a hidden ground truth.

Tasks use the [Harbor](https://docs.harborframework.com/) task format and follow the [Terminal-Bench](https://github.com/harbor-framework/terminal-bench) contribution rules, so a task can move to Terminal-Bench by changing one line (`[task] name`).

> Status: work in progress. No task is calibrated yet; see [Status](#status).

## Tasks

| Task | What the agent gets | What it submits | Pass condition |
|---|---|---|---|
| [look-transfer](tasks/look-transfer/) | RAW A, A after grading, RAW B | `/app/output/look.json` | B graded with the submitted look is within a ΔE00 threshold of B graded with the hidden look |

`experimental/` holds style tasks after famous photographers. They have no ground truth, are judged by people, and are not Terminal-Bench tasks.

## A look

```json
{"stack": [
  {"operation": "exposure", "params": {"exposure": 0.35}},
  {"operation": "colorbalancergb", "params": {"shadows_H": 205, "shadows_C": 0.14}}
]}
```

Fields left out keep darktable's defaults. Inside a task, `python3 /app/render.py --schema` lists the modules and `--schema MODULE` their fields, ranges and defaults. `render.py` packs the JSON into darktable's binary parameters (`lib/darkroom/pack.py`) and calls `darktable-cli`.

Allowed modules: exposure, colorbalancergb, colorequal, sigmoid, agx, vignette, grain. White balance, color calibration and curves are left out: their defaults depend on the image or they hold point arrays, so they cannot be packed without darktable.

## Layout

```
tasks/          Harbor tasks; each one builds on its own
lib/darkroom/   shared code, the only place to edit it
  render.py     look.json -> XMP -> darktable-cli -> PNG
  pack.py       readable params <-> darktable's binary params
  modules.json  struct layouts for the pinned darktable commit (scripts/dump_modules.py)
  metrics.py    CIEDE2000, tonal-zone means
scripts/
  sync.py       copies lib/ into each task; --check in CI
  dump_modules.py  regenerates modules.json
  lint/rules/   Terminal-Bench's lint rules (Apache-2.0), org set to darkroom-bench
docs/           task guidelines, Harbor task template, lessons
experimental/   photographer-style tasks without ground truth
tools/          pilot tools: MCP trace proxy, replay viewer
```

## Run a task

```bash
harbor run -p tasks/look-transfer -a oracle      # must pass
harbor run -p tasks/look-transfer -a nop         # must fail
harbor run -p tasks/look-transfer -a claude-code -m anthropic/claude-opus-5-5
```

## Status

- [x] `pack.py` matches darktable's own encoder byte for byte (`lib/darkroom/tests`).
- [x] Build the task images; check that `darktable-cli` (built from source) runs headless.
- [x] Check that two renders of the same look are identical on CPU.
- [ ] Add the RAW files for look-transfer (CC0 or CC BY, under 30 MB each).
- [ ] Calibrate the ΔE00 thresholds: oracle 5/5, nop fails.
- [ ] Author writes `instruction.md` and the README explanations by hand.

## License

Code: Apache-2.0. `scripts/lint/rules/` is copied from Terminal-Bench (Apache-2.0). Image data: see [DATA_LICENSES.md](DATA_LICENSES.md).
