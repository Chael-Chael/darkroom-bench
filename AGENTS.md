# Agent guide

- Read docs/LESSONS.md before you start a task, and add to it when something goes wrong.
- Edit shared code only in `lib/darkroom/`. Then run `python scripts/sync.py`. Never edit the copies inside `tasks/*/environment` or `tasks/*/tests`.
- Each task must pass Terminal-Bench's lint rules (`scripts/lint/rules/`). Read `docs/task-guidelines.md` and Terminal-Bench's [task guidelines](https://github.com/harbor-framework/terminal-bench/blob/main/docs/task-guidelines.md).
- The task author writes `instruction.md` and the README explanations. Agents may draft code, never those texts.
- `modules.json` must describe the darktable release the Dockerfiles pin. If you change the release, rerun `scripts/dump_modules.py --tag <release tag>`.
- Never commit images that are not listed in DATA_LICENSES.md.
