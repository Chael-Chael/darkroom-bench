# Contributing

Darkroom Bench follows the Terminal-Bench process, so a finished task can be proposed there.

1. **Calibrate.** Read [docs/task-guidelines.md](docs/task-guidelines.md), Terminal-Bench's [task guidelines](https://github.com/harbor-framework/terminal-bench/blob/main/docs/task-guidelines.md) and [CONTRIBUTING](https://github.com/harbor-framework/terminal-bench/blob/main/CONTRIBUTING.md).
2. **Propose.** Write a one-page proposal: the instruction, the environment, the verification, and why the task is hard, realistic and valuable. Open an issue with it.
3. **Implement.** Copy [docs/task-template.toml](docs/task-template.toml) into `tasks/<name>/task.toml` (at most 3 hyphen-separated words in the name). Add `instruction.md`, `README.md`, `environment/`, `solution/` and `tests/`, then run `python scripts/sync.py`.
4. **Check.**
   - The oracle passes 5 runs out of 5: `harbor run -p tasks/<name> -a oracle`.
   - The nop agent fails: `harbor run -p tasks/<name> -a nop`.
   - Run one strong model 3 to 5 times and write down why it fails.
5. **Open a PR.** Fill in the template. The author writes `instruction.md`, the README explanations and the PR description by hand.

To move a task to Terminal-Bench, change `[task] name` from `darkroom-bench/<name>` to `terminal-bench/<name>` and follow their process.
