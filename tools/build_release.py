#!/usr/bin/env python3
"""Build the claude.ai upload ZIP and check that versions agree.

  python tools/build_release.py           # writes dist/title-abstract-screening-<version>.zip
  python tools/build_release.py --check   # version and file checks only
"""
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "title-abstract-screening"
SKILL = os.path.join(ROOT, "skills", NAME)


def versions():
    skill = open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8").read()
    v_skill = re.search(r'version:\s*"([^"]+)"', skill).group(1)
    v_plugin = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))["version"]
    v_cff = re.search(r"^version:\s*(\S+)", open(os.path.join(ROOT, "CITATION.cff"), encoding="utf-8").read(), re.M).group(1)
    return {"SKILL.md": v_skill, "plugin.json": v_plugin, "CITATION.cff": v_cff}


def main():
    v = versions()
    if len(set(v.values())) != 1:
        sys.exit(f"version mismatch: {v}")
    name = re.search(r"^name:\s*(\S+)", open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8").read(), re.M).group(1)
    if name != NAME:
        sys.exit(f"SKILL.md name {name!r} must match folder {NAME!r}")
    if os.path.exists(os.path.join(SKILL, "references", "local-conventions.md")):
        sys.exit("references/local-conventions.md is personal and must not be published")
    version = v["SKILL.md"]
    print(f"version {version} consistent")
    if "--check" in sys.argv:
        return
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", f"{NAME}-{version}.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(SKILL):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for fn in sorted(files):
                full = os.path.join(base, fn)
                z.write(full, os.path.join(NAME, os.path.relpath(full, SKILL)))
    print(f"written {out}")


if __name__ == "__main__":
    main()
