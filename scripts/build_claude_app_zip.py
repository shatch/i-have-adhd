#!/usr/bin/env python3
"""Package a SKILL.md as an uploadable skill ZIP for the Claude app
(claude.ai, Claude Desktop chat, Projects and Cowork).

The Claude app installs skills from Customize > Skills > Upload a skill.
It expects a ZIP whose top level is a folder named after the skill:

    i-have-adhd.zip
    └── i-have-adhd/
        ├── SKILL.md
        └── LICENSE

Frontmatter keys outside the Agent Skills specification (for example the
Claude Code-only `disable-model-invocation`) are dropped from the packaged
copy so the upload does not depend on how the app treats unknown keys. The
source file is never modified.

Usage:
    python3 scripts/build_claude_app_zip.py \
        --skill skills/i-have-adhd/SKILL.md --out dist/i-have-adhd-claude-app.zip

Standard library only; writes nothing outside --out.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

# Top-level frontmatter keys defined by the Agent Skills specification.
SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
FIXED_DATE = (1980, 1, 1, 0, 0, 0)  # reproducible archives


class SkillError(ValueError):
    pass


def split_frontmatter(text: str) -> tuple[list[str], str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise SkillError("SKILL.md must start with a '---' frontmatter block")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "".join(lines[i + 1 :])
    raise SkillError("frontmatter block is not closed with '---'")


def filter_frontmatter(fm_lines: list[str]) -> tuple[list[str], dict[str, str], list[str]]:
    """Keep spec keys (with their indented children); return kept lines,
    top-level scalar values, and the names of dropped keys."""
    kept: list[str] = []
    values: dict[str, str] = {}
    dropped: list[str] = []
    keep_current = True
    key_re = re.compile(r"^([A-Za-z0-9_-]+):(.*)$")
    for line in fm_lines:
        m = key_re.match(line.rstrip("\r\n"))
        if m:
            key, rest = m.group(1), m.group(2).strip()
            keep_current = key in SPEC_KEYS
            if keep_current:
                values[key] = rest
            else:
                dropped.append(key)
        if keep_current:
            kept.append(line)
    return kept, values, dropped


def unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        inner = value[1:-1]
        return inner.replace("''", "'") if value[0] == "'" else inner
    return value


def validate(values: dict[str, str]) -> str:
    name = unquote(values.get("name", ""))
    description = unquote(values.get("description", ""))
    if not name:
        raise SkillError("frontmatter is missing 'name'")
    if len(name) > MAX_NAME or not NAME_RE.match(name):
        raise SkillError(f"invalid name {name!r}: lowercase letters, digits and hyphens, max {MAX_NAME}")
    if not description:
        raise SkillError("frontmatter is missing 'description'")
    if len(description) > MAX_DESCRIPTION:
        raise SkillError(f"description is {len(description)} chars; max {MAX_DESCRIPTION}")
    if "<" in description or ">" in description:
        raise SkillError("description must not contain angle brackets")
    return name


def build(skill_path: Path, out_path: Path, license_path: Path | None) -> tuple[str, list[str]]:
    text = skill_path.read_text(encoding="utf-8")
    fm_lines, body = split_frontmatter(text)
    kept, values, dropped = filter_frontmatter(fm_lines)
    name = validate(values)
    packaged = "---\n" + "".join(kept) + "---\n" + body

    out_path.parent.mkdir(parents=True, exist_ok=True)
    entries = [(f"{name}/SKILL.md", packaged.encode("utf-8"))]
    if license_path is not None:
        entries.append((f"{name}/LICENSE", license_path.read_bytes()))
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in entries:
            info = zipfile.ZipInfo(arcname, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, data)
    return name, dropped


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--skill", type=Path, required=True, help="path to SKILL.md")
    parser.add_argument("--out", type=Path, required=True, help="output .zip path")
    parser.add_argument("--license", type=Path, default=None, help="LICENSE file to include")
    args = parser.parse_args(argv)
    if args.out.suffix != ".zip":
        parser.error("--out must end in .zip")
    try:
        name, dropped = build(args.skill, args.out, args.license)
    except (OSError, SkillError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    note = f" (dropped non-spec keys: {', '.join(dropped)})" if dropped else ""
    print(f"built {args.out} with {name}/SKILL.md{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
