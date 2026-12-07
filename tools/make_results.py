"""Build results.html: reference / start / agent final for each style-task run."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "viewer"  # results.html sits next to the replay viewer
RUNS = ROOT / "runs"


def main():
    idx = json.loads((RUNS / "index.json").read_text(encoding="utf-8"))
    latest = {}
    for r in idx:  # keep the latest run per task name
        run = json.loads((RUNS / r["id"] / "run.json").read_text(encoding="utf-8"))
        if run["task"].get("reference") and not run["task"].get("ground_truth"):
            latest[run["task"]["name"]] = (r["id"], run)
    cards = []
    for name, (rid, run) in latest.items():
        steps = [json.loads(l) for l in (RUNS / rid / "steps.jsonl").read_text(encoding="utf-8").splitlines() if l]
        imgs = [s for s in steps if s.get("image")]
        if not imgs:
            continue
        first, last = imgs[0], imgs[-1]
        de0 = (first.get("metrics") or {}).get("zone_de")
        de1 = (last.get("metrics") or {}).get("zone_de")
        mods = sorted({e["operation"] for e in last.get("stack", [])})
        ref = f"runs/{rid}/{run['task']['reference']}"
        cards.append(f"""<section>
<h2>{name}</h2>
<p class="meta">{len(steps)} 次渲染 · {last['t']:.0f} 秒 · 分区 ΔE {de0} → <b>{de1}</b> · {' / '.join(mods)} · <a href="index.html">回放</a></p>
<div class="row">
<figure><img src="{ref}"><figcaption>参考</figcaption></figure>
<figure><img src="runs/{rid}/{first['image']}"><figcaption>原片默认渲染</figcaption></figure>
<figure><img src="runs/{rid}/{last['image']}"><figcaption>agent 结果</figcaption></figure>
</div></section>""")
    html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>仿色结果</title>
<style>
:root{{--bg:#f6f5f2;--panel:#fff;--ink:#1d1d1f;--mute:#77756f;--line:#e4e1da;--accent:#c2532b}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141414;--panel:#1d1d1d;--ink:#ecebe8;--mute:#9a978f;--line:#2e2d2b;--accent:#e2774f}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,"Segoe UI","Noto Sans SC",sans-serif}}
main{{max-width:1500px;margin:0 auto;padding:16px;display:grid;gap:22px}}
h2{{font-size:17px;margin:0}}.meta{{color:var(--mute);margin:2px 0 8px}}.meta a{{color:var(--accent)}}
.row{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}
figure{{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden}}
figure img{{display:block;width:100%;height:340px;object-fit:contain;background:#0002}}
figcaption{{font-size:12px;color:var(--mute);padding:5px 10px}}
@media (max-width:700px){{.row{{grid-template-columns:1fr}}}}
</style></head><body><main>{''.join(cards)}</main></body></html>"""
    (ROOT / "results.html").write_text(html, encoding="utf-8")
    print(len(cards), "tasks")


if __name__ == "__main__":
    main()
