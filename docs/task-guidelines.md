# Task guidelines for color-grading tasks

These rules add to Terminal-Bench's six requirements (verifiable, well-specified, solvable, difficult, realistic, outcome-verified).

## Ground truth

- A Terminal-Bench task needs a hidden look that produces the target. Render the target from the hidden look with the task's own `render.py`; never use an image graded in another program.
- The verifier renders the ground truth again at grading time, in the verifier image, so that both renders use the same darktable build.
- Keep a fixture check: the visible reference must match the verifier's render of the hidden look.

## Solvable without seeing

- Some agents cannot look at images. A task must be solvable by measuring pixels, for example by rendering candidates on the image the agent has the reference for and comparing them.

## Thresholds

- Calibrate the ΔE00 threshold in the verifier image: the oracle passes 5 runs out of 5, the nop agent fails, and a look fitted only to the visible image fails when it does not transfer.
- Write the calibration numbers in the task README under "Verification explanation".

## Scenes

- The RAWs must contain the tones and colors the look acts on. A look that warms skin needs skin; a look that cools shadows needs real shadows.
- Use RAWs under 30 MB with a license listed in DATA_LICENSES.md.

## Modules

- Use only modules in `lib/darkroom/modules.json`. A look should change several of them, so that no single slider explains it.
