#!/usr/bin/env python3
"""Check all skills and repo release metadata, and build claude.ai upload ZIPs
for chat-viable skills.

  python tools/build_release.py           # check everything and write dist/<skill>-<version>.zip
  python tools/build_release.py --check   # metadata, naming and hygiene checks only
"""
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, "skills")
AGENTS_SKILLS_DIR = os.path.join(ROOT, ".agents", "skills")

# Only skills designed for claude.ai web upload get a release ZIP.
# Agent-only skills (such as full-text-screening) are installed via Claude Code or Codex.
CHAT_ZIP_SKILLS = {"title-abstract-screening", "search-strategy"}

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")


def parse_frontmatter(skill_md):
    m = re.match(r"^---\n(.*?)\n---", skill_md, re.S)
    if not m:
        sys.exit("error: missing YAML frontmatter in SKILL.md")
    fm = m.group(1)
    name_m = re.search(r"^name:\s*(\S+)", fm, re.M)
    ver_m = re.search(r'version:\s*"([^"]+)"', fm)
    desc_m = re.search(r'^description:\s*"([^"]+)"', fm, re.M)
    return {
        "name": name_m.group(1) if name_m else "",
        "version": ver_m.group(1) if ver_m else "",
        "description": desc_m.group(1) if desc_m else "",
    }


def repo_versions():
    plugin = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))
    market = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
    cff = open(os.path.join(ROOT, "CITATION.cff"), encoding="utf-8").read()
    v_cff = re.search(r"^version:\s*(\S+)", cff, re.M).group(1)
    return {
        "plugin.json": plugin["version"],
        "marketplace.json": market["plugins"][0]["version"],
        "CITATION.cff": v_cff,
    }


def discover_skills():
    skills = {}
    for entry in sorted(os.listdir(SKILLS_DIR)):
        full = os.path.join(SKILLS_DIR, entry)
        skill_md_path = os.path.join(full, "SKILL.md")
        if not os.path.isdir(full) or not os.path.isfile(skill_md_path):
            continue
        fm = parse_frontmatter(open(skill_md_path, encoding="utf-8").read())
        if fm["name"] != entry:
            sys.exit(f"error: {entry}/SKILL.md name {fm['name']!r} must match folder {entry!r}")
        if not SEMVER_RE.match(fm["version"]):
            sys.exit(f"error: {entry}/SKILL.md has invalid metadata.version {fm['version']!r}")
        if not fm["description"] or len(fm["description"]) > 1024:
            sys.exit(f"error: {entry}/SKILL.md description must be 1..1024 characters (got {len(fm['description'])})")
        if os.path.exists(os.path.join(full, "references", "local-conventions.md")):
            sys.exit(f"error: {entry}/references/local-conventions.md is personal and must not be published")
        codex_md = os.path.join(AGENTS_SKILLS_DIR, entry, "SKILL.md")
        if not os.path.isfile(codex_md):
            sys.exit(f"error: missing Codex discovery link/copy at .agents/skills/{entry}/SKILL.md")
        skills[entry] = fm["version"]
    if not skills:
        sys.exit("error: no skills found under skills/")
    return skills


def main():
    rv = repo_versions()
    if len(set(rv.values())) != 1:
        sys.exit(f"error: repository version mismatch: {rv}")
    skills = discover_skills()
    print(f"repo version {rv['plugin.json']} consistent ({', '.join(f'{k} {v}' for k, v in skills.items())})")
    if "--check" in sys.argv:
        return
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    for name, version in skills.items():
        if name not in CHAT_ZIP_SKILLS:
            print(f"skipping claude.ai ZIP for agent-only skill: {name}")
            continue
        skill_dir = os.path.join(SKILLS_DIR, name)
        out = os.path.join(ROOT, "dist", f"{name}-{version}.zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for base, dirs, files in os.walk(skill_dir):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for fn in sorted(files):
                    full = os.path.join(base, fn)
                    z.write(full, os.path.join(name, os.path.relpath(full, skill_dir)))
        print(f"written {out}")


if __name__ == "__main__":
    main()
