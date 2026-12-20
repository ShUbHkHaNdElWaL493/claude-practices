#!/usr/bin/env python3
"""Deep-merge Claude Code settings.json files (stdlib only).

Usage: merge_settings.py OUT IN [IN ...]

- objects are merged recursively
- lists are unioned, keeping order (items compared by JSON value); this covers permission rules and hooks
- scalars: the later file wins
Missing input files are skipped. OUT may also be one of the inputs.
"""

import json
import sys
from pathlib import Path


def mergeValues(base, overlay):
    if isinstance(base, dict) and isinstance(overlay, dict):
        out = dict(base)
        for key, value in overlay.items():
            out[key] = mergeValues(out[key], value) if key in out else value
        return out
    if isinstance(base, list) and isinstance(overlay, list):
        out = list(base)
        seen = {json.dumps(x, sort_keys=True) for x in out}
        for item in overlay:
            k = json.dumps(item, sort_keys=True)
            if k not in seen:
                seen.add(k)
                out.append(item)
        return out
    return overlay


def mergeFiles(paths):
    result = {}
    for p in paths:
        p = Path(p)
        if p.is_file():
            text = p.read_text().strip()
            if text:
                result = mergeValues(result, json.loads(text))
    return result


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    out, inputs = Path(argv[1]), argv[2:]
    merged = mergeFiles(inputs)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(merged, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
