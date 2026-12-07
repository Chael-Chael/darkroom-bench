"""Regenerate lib/darkroom/modules.json from a darktable build's own introspection.

Usage: python scripts/dump_modules.py <path to darktable-mcp> --tag <git ref>

darktable-mcp reports each module's struct layout: field order, types, offsets,
ranges and defaults. The task images build darktable from a fixed commit
(DARKTABLE_COMMIT in the task Dockerfiles, now e577330ea3); use the
darktable-mcp from that same build and pass the commit as --tag. The script
reads the same structs from that ref's source on GitHub and checks them against
the dump:

- same module version: the field names must match exactly;
- older version: its fields must be a leading part of the newer struct, and the
  dump is cut to them (darktable appends new fields at the end).

Anything else stops the script; then write the layout by hand.
"""
import argparse
import json
import re
import urllib.request
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "lib" / "darkroom" / "modules.json"

# Modules an agent may use. Modules whose defaults depend on the image
# (temperature, channelmixerrgb) or that hold curve arrays (rgbcurve) are left
# out: pack.py cannot rebuild their defaults without darktable.
MODULES = ["exposure", "colorbalancergb", "colorequal", "sigmoid", "agx", "vignette", "grain"]


class Mcp:
    def __init__(self, exe, configdir):
        self.p = subprocess.Popen(
            [exe, "--core", "--configdir", configdir, "--cachedir", str(Path(configdir) / "cache")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        self.n = 0
        self.call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": "dump_modules", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def call(self, method, params):
        self.n += 1
        self.send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})
        while True:
            msg = json.loads(self.p.stdout.readline())
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg["result"]

    def tool(self, name, args):
        res = self.call("tools/call", {"name": name, "arguments": args})
        if res.get("isError"):
            raise RuntimeError(res["content"][0]["text"])
        return json.loads(res["content"][0]["text"])

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=30)


def source_struct(op, tag):
    """(version, field names) of dt_iop_<op>_params_t in darktable's source at `tag`."""
    url = f"https://raw.githubusercontent.com/darktable-org/darktable/{tag}/src/iop/{op}.c"
    src = urllib.request.urlopen(url, timeout=60).read().decode()
    version = int(re.search(r"DT_MODULE_INTROSPECTION\(\s*(\d+)", src).group(1))
    body = re.search(r"typedef struct dt_iop_%s_params_t\s*\{(.*?)\}\s*dt_iop_%s_params_t;" % (op, op), src, re.S).group(1)
    body = re.sub(r"/\*.*?\*/|//[^\n]*", "", body, flags=re.S)
    names = []
    for ctype, name in re.findall(r"(\w+)\s+(\w+)\s*;", body):
        names += ["x", "y"] if ctype == "dt_iop_vector_2d_t" else [name]
    return version, names


def fit_to_tag(op, entry, tag):
    version, names = source_struct(op, tag)
    dumped = [f["name"] for f in entry["fields"]]
    if version == entry["version"] and names == dumped:
        return entry
    if version < entry["version"] and dumped[:len(names)] == names:
        fields = entry["fields"][:len(names)]
        print(f"{op}: v{entry['version']} -> v{version} at {tag}, dropped {', '.join(dumped[len(names):])}")
        return {"version": version, "size": fields[-1]["offset"] + 4, "fields": fields}
    raise SystemExit(f"{op}: struct at {tag} (v{version}) does not match the dump (v{entry['version']}); "
                     f"source fields: {names}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exe")
    ap.add_argument("--configdir")
    ap.add_argument("--tag", required=True, help="darktable git tag the task images pin")
    a = ap.parse_args()
    configdir = a.configdir or tempfile.mkdtemp(prefix="dt-dump-")
    mcp = Mcp(a.exe, configdir)
    out = {}
    for op in MODULES:
        s = mcp.tool("module_schema", {"operation": op})
        out[op] = {"version": s["params_version"], "size": s["params_size"], "fields": [
            {k: f[k] for k in ("name", "type", "offset", "min", "max", "default", "values") if k in f}
            for f in s["fields"]]}
    mcp.close()
    out = {op: fit_to_tag(op, entry, a.tag) for op, entry in out.items()}
    OUT.write_text(json.dumps({"darktable": a.tag, "modules": out}, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(out)} modules, {a.tag})")


if __name__ == "__main__":
    main()
