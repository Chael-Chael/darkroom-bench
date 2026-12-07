"""MCP stdio proxy for darktable-mcp that records every render step.

Usage: python trace_proxy.py -- <darktable-mcp.exe> [args...]

Messages pass through unchanged in both directions. When the client calls
`render`, the proxy saves the request stack and the returned preview into
tools/viewer/runs/<run-id>/ and computes metrics against the current
task (task.json). The metrics are never sent back to the agent.
"""
import base64
import datetime as dt
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import os

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "lib" / "darkroom"))
import metrics  # noqa: E402

RUNS = ROOT / "tools" / "viewer" / "runs"
# CG_TASK names a folder in experimental/tasks/; paths in its task.json are relative to the repo root.
TASK_FILE = ROOT / "experimental" / "tasks" / os.environ.get("CG_TASK", "") / "task.json"


def log(*a):
    print("[trace]", *a, file=sys.stderr, flush=True)


def flatten(stack):
    """Turn a stack into {"op#prio.field": value} for diffing."""
    flat = {}
    for e in stack or []:
        key = f'{e.get("operation")}#{e.get("multi_priority", 0)}'
        if "params" in e:
            for k, v in e["params"].items():
                flat[f"{key}.{k}"] = v
        elif "blob_hex" in e:
            flat[f"{key}.blob_hex"] = e["blob_hex"]
        if e.get("enabled") is False:
            flat[f"{key}.enabled"] = False
    return flat


class Run:
    def __init__(self):
        self.id = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        self.dir = RUNS / self.id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.t0 = time.time()
        self.step = 0
        self.prev = {}
        self.lock = threading.Lock()
        self.task = self._snapshot_task()
        (self.dir / "run.json").write_text(
            json.dumps({"id": self.id, "started": dt.datetime.now().isoformat(timespec="seconds"),
                        "task": self.task}, ensure_ascii=False, indent=1), encoding="utf-8")
        (self.dir / "steps.jsonl").touch()
        self._update_index()
        log("run", self.id)

    def _snapshot_task(self):
        if not TASK_FILE.exists():
            return {}
        task = json.loads(TASK_FILE.read_text(encoding="utf-8"))
        same_gt = task.get("ground_truth") and task.get("ground_truth") == task.get("reference")
        for key in ("reference", "ground_truth", "start"):
            if key == "ground_truth" and same_gt:
                task[key] = task["reference"]
                continue
            src = task.get(key)
            if src:
                src_path = (ROOT / src) if not Path(src).is_absolute() else Path(src)
                if src_path.exists():
                    dst = f"{key}{src_path.suffix.lower()}"
                    shutil.copyfile(src_path, self.dir / dst)
                    task[key] = dst
                else:
                    task[key] = None
        return task

    def _update_index(self):
        RUNS.mkdir(exist_ok=True)
        idx_path = RUNS / "index.json"
        try:
            idx = json.loads(idx_path.read_text(encoding="utf-8"))
        except Exception:
            idx = []
        idx = [r for r in idx if r.get("id") != self.id]
        idx.append({"id": self.id, "name": self.task.get("name", ""), "steps": self.step})
        idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")

    def record(self, args, result, error=None):
        with self.lock:
            self.step += 1
            n = self.step
            stack = args.get("stack", [])
            flat = flatten(stack)
            diff = {k: [self.prev.get(k), v] for k, v in flat.items() if self.prev.get(k) != v}
            diff.update({k: [v, None] for k, v in self.prev.items() if k not in flat})
            self.prev = flat
            options = {k: v for k, v in args.items() if k not in ("input", "stack", "width", "height")}
            rec = {"step": n, "t": round(time.time() - self.t0, 1), "input": args.get("input"), "options": options,
                   "stack": stack, "diff": diff, "image": None, "metrics": None, "error": error}
            img_path = None
            if result:
                for c in result.get("content", []):
                    if c.get("type") == "image":
                        img_path = self.dir / f"step{n:03d}.png"
                        img_path.write_bytes(base64.b64decode(c["data"]))
                        rec["image"] = img_path.name
                        break
            if img_path is not None:
                try:
                    ref = self.dir / self.task["reference"] if self.task.get("reference") else None
                    gt = self.dir / self.task["ground_truth"] if self.task.get("ground_truth") else None
                    rec["metrics"] = metrics.compute(img_path, ref, gt)
                except Exception as e:  # metrics must never break the agent's session
                    rec["metrics"] = {"error": str(e)}
            with open(self.dir / "steps.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            self._update_index()
            log("step", n, "diff", len(diff))


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == "--":
        argv = argv[1:]
    child = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
    pending = {}  # request id -> render arguments
    run = None
    run_lock = threading.Lock()
    out = sys.stdout.buffer

    def get_run():
        nonlocal run
        with run_lock:
            if run is None:
                run = Run()
            return run

    def client_to_server():
        for line in sys.stdin.buffer:
            try:
                msg = json.loads(line)
                if msg.get("method") == "tools/call" and msg["params"].get("name") == "render":
                    pending[msg.get("id")] = msg["params"].get("arguments", {})
            except Exception:
                pass
            child.stdin.write(line)
            child.stdin.flush()
        child.stdin.close()

    threading.Thread(target=client_to_server, daemon=True).start()

    for line in child.stdout:
        out.write(line)
        out.flush()
        try:
            msg = json.loads(line)
        except Exception:
            continue
        mid = msg.get("id")
        if mid in pending:
            args = pending.pop(mid)
            if "error" in msg:
                err = msg["error"].get("message", "error")
                threading.Thread(target=get_run().record, args=(args, None, err), daemon=True).start()
            else:
                res = msg.get("result", {})
                err = None
                if res.get("isError"):
                    err = " ".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")[:500]
                threading.Thread(target=get_run().record, args=(args, res, err), daemon=True).start()
    child.wait()


if __name__ == "__main__":
    main()
