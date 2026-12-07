"""Copy the shared code in lib/darkroom/ into every task, and each task's
environment/data/ into its tests/data/.

Terminal-Bench tasks must build on their own, so each task carries its own
copy. lib/darkroom/ is the only place to edit; this script overwrites the copies.

  python scripts/sync.py           copy
  python scripts/sync.py --check   exit 1 if any copy differs (CI)
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "lib" / "darkroom"
# Which shared files each part of a task gets. The agent's environment has no
# metrics.py: the grading metric stays hidden.
TARGETS = {
    "environment": ["render.py", "pack.py", "modules.json"],
    "tests": ["render.py", "pack.py", "modules.json", "metrics.py"],
}


def main():
    check = "--check" in sys.argv
    stale = []
    for task in sorted(p for p in (ROOT / "tasks").iterdir() if (p / "task.toml").is_file()):
        for part, names in TARGETS.items():
            for name in names:
                src, dst = LIB / name, task / part / name
                if dst.is_file() and dst.read_bytes() == src.read_bytes():
                    continue
                stale.append(dst.relative_to(ROOT))
                if not check:
                    shutil.copyfile(src, dst)
        # The verifier runs in its own image, so it needs its own copy of the inputs.
        for src in sorted((task / "environment" / "data").glob("*")):
            dst = task / "tests" / "data" / src.name
            if src.is_file() and not (dst.is_file() and dst.read_bytes() == src.read_bytes()):
                stale.append(dst.relative_to(ROOT))
                if not check:
                    shutil.copyfile(src, dst)
    for path in stale:
        print(("differs: " if check else "updated: ") + str(path).replace("\\", "/"))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
