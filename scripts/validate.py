#!/usr/bin/env python3
"""Validate all skills and manifests in agent-skills.

Checks:
- Every directory under skills/ has a SKILL.md with valid YAML frontmatter.
- Frontmatter `name` matches the directory name (lowercase [a-z0-9-]+).
- Frontmatter `description` is non-empty and <= 1024 characters.
- Manual-only skills are manual in every agent: `disable-model-invocation: true` in
  SKILL.md and `allow_implicit_invocation: false` in agents/openai.yaml go together.
- No broken relative markdown links inside SKILL.md or references/.
- .claude-plugin/marketplace.json and .claude-plugin/plugin.json parse cleanly.
- No skills inside in-progress/ are accidentally promoted into skills/.
- No obvious hardcoded local user home paths (/home/<user>/ or /Users/<user>/).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
IN_PROGRESS_DIR = ROOT / "in-progress"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LOCAL_PATH_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return None
    fm_lines = lines[1:end]
    result: dict[str, str] = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if ":" not in line:
            i += 1
            continue
        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()
        if val in (">-", ">", "|-", "|"):
            block: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith(" ") or fm_lines[i].strip() == ""):
                block.append(fm_lines[i].strip())
                i += 1
            result[key] = " ".join(part for part in block if part).strip()
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        result[key] = val
        i += 1
    return result


def codex_manual(text: str) -> bool:
    """Whether an agents/openai.yaml keeps Codex from starting the skill by itself."""
    in_policy = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line:
            continue
        if not line[0].isspace():
            in_policy = line == "policy:"
        elif in_policy and re.fullmatch(r"\s+allow_implicit_invocation:\s*false", line):
            return True
    return False


def check_manual(sdir: Path, fm: dict[str, str], errors: list[str]) -> None:
    """Claude Code, Grok, agy and craze read the frontmatter key. Codex reads only its own file."""
    rel = sdir.relative_to(ROOT)
    mark = fm.get("disable-model-invocation", "false")
    if mark not in ("true", "false"):
        errors.append(f"{rel}/SKILL.md: disable-model-invocation must be true or false, not {mark!r}")
        return
    openai = sdir / "agents" / "openai.yaml"
    codex = openai.is_file() and codex_manual(openai.read_text(encoding="utf-8"))
    if mark == "true" and not codex:
        errors.append(
            f"{rel}: manual-only, but Codex can start it by itself. Add agents/openai.yaml with\n"
            "  policy:\n    allow_implicit_invocation: false"
        )
    if codex and mark != "true":
        errors.append(f"{rel}: manual-only in Codex alone. Add `disable-model-invocation: true` to SKILL.md")


def check_links(md_path: Path, errors: list[str]) -> None:
    text = md_path.read_text(encoding="utf-8")
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in MD_LINK_RE.finditer(line):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = target.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (md_path.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"{md_path.relative_to(ROOT)}: broken link -> {target}")


def check_local_paths(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    for lineno, line in enumerate(text.splitlines(), start=1):
        if LOCAL_PATH_RE.search(line):
            errors.append(f"{path.relative_to(ROOT)}:{lineno}: hardcoded local home path")


def main() -> int:
    errors: list[str] = []

    for rel in (".claude-plugin/marketplace.json", ".claude-plugin/plugin.json"):
        p = ROOT / rel
        if not p.is_file():
            errors.append(f"missing manifest: {rel}")
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON: {exc}")

    if not SKILLS_DIR.is_dir():
        errors.append("missing skills/ directory")
    else:
        skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
        if not skill_dirs:
            errors.append("no skills found under skills/")
        for sdir in skill_dirs:
            skill_md = sdir / "SKILL.md"
            if not skill_md.is_file():
                errors.append(f"{sdir.relative_to(ROOT)}: missing SKILL.md")
                continue
            text = skill_md.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            if fm is None:
                errors.append(f"{skill_md.relative_to(ROOT)}: missing or unclosed YAML frontmatter")
                continue
            name = fm.get("name", "")
            desc = fm.get("description", "")
            if name != sdir.name:
                errors.append(f"{skill_md.relative_to(ROOT)}: frontmatter name {name!r} != directory {sdir.name!r}")
            if not NAME_RE.match(name):
                errors.append(f"{skill_md.relative_to(ROOT)}: invalid skill name {name!r}")
            if not desc:
                errors.append(f"{skill_md.relative_to(ROOT)}: missing description")
            elif len(desc) > 1024:
                errors.append(f"{skill_md.relative_to(ROOT)}: description is {len(desc)} chars (max 1024)")

            check_manual(sdir, fm, errors)

            for f in sorted(sdir.rglob("*")):
                if not f.is_file():
                    continue
                if f.suffix == ".md":
                    check_links(f, errors)
                if f.suffix in (".md", ".css", ".html", ".sh", ".yml", ".yaml", ".json", ".py"):
                    check_local_paths(f, errors)

    if IN_PROGRESS_DIR.is_dir():
        promoted = {p.name for p in SKILLS_DIR.iterdir() if p.is_dir()} if SKILLS_DIR.is_dir() else set()
        for p in sorted(IN_PROGRESS_DIR.iterdir()):
            if p.is_dir() and p.name in promoted:
                errors.append(f"in-progress/{p.name}: duplicates promoted skill skills/{p.name}")

    readme = ROOT / "README.md"
    if readme.is_file():
        check_local_paths(readme, errors)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    count = len([p for p in SKILLS_DIR.iterdir() if p.is_dir()])
    print(f"OK: validated {count} skills and plugin manifests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
