"""Verify every enabled definition's module+constructor resolves inside its docker image."""
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from ann_benchmarks.datasets import get_dataset
from ann_benchmarks.definitions import get_definitions

repo = Path(__file__).resolve().parent.parent
pairs = defaultdict(set)
for name in ("sift-128-euclidean", "gist-960-euclidean"):
    ds, dim = get_dataset(name)
    for d in get_definitions(
        dimension=dim,
        point_type=ds.attrs.get("point_type", "float"),
        distance_metric=ds.attrs["distance"],
        count=10,
        base_dir="ann_benchmarks/algorithms",
    ):
        if not d.disabled:
            pairs[d.docker_tag].add((d.module, d.constructor))

rc = 0
for tag, mc in sorted(pairs.items()):
    checks = "import numpy; " + "; ".join(
        f"import importlib, inspect; m=importlib.import_module('{mod}.module'); c=getattr(m,'{ctor}'); print('ok {mod}.{ctor}', inspect.signature(c.__init__))"
        for mod, ctor in sorted(mc)
    )
    cmd = [
        "docker", "run", "--rm", "--entrypoint", "python",
        "-v", f"{repo}/ann_benchmarks:/home/app/ann_benchmarks:ro",
        "-w", "/home/app", tag, "-c", checks,
    ]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    out = (p.stdout + p.stderr).strip().splitlines()
    for line in out[-len(mc):] if p.returncode == 0 else out[-5:]:
        print(f"[{tag}] {line}")
    if p.returncode != 0:
        rc = 1
        print(f"[{tag}] FAILED rc={p.returncode}")
sys.exit(rc)