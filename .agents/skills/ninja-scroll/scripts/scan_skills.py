#!/usr/bin/env python3
"""Live YAML frontmatter scanner for Ninja Scroll (single source of truth)."""

import json
import pathlib
import re


def parse_frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return "", ""
    fm = m.group(1)
    nm = re.search(r"^name:\s*(.+)$", fm, re.M)
    name = nm.group(1).strip().strip("'\"") if nm else ""
    dm = re.search(r"^description:\s*(?:[>|][-+]?\s*\r?\n((?:[ \t]+.+\r?\n?|\r?\n)+)|(.+))$", fm, re.M)
    desc = re.sub(r"\s+", " ", (dm.group(1) or dm.group(2) or "")).strip().strip("'\"") if dm else ""
    return name, desc


def main() -> None:
    roots = [
        ("workspace", pathlib.Path.cwd() / ".agents" / "skills"),
        ("global", pathlib.Path.home() / ".gemini" / "config" / "skills"),
    ]
    skills: dict[str, dict] = {}
    restricted: list[str] = []

    for scope, root in roots:
        try:
            if not root.is_dir():
                continue
            paths = sorted(root.glob("*/SKILL.md"))
        except OSError:
            restricted.append(str(root))
            continue

        for p in paths:
            try:
                txt = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            name, desc = parse_frontmatter(txt)
            if not name:
                name = p.parent.name
            first_sentence = desc.split(". ")[0].rstrip(".") + "." if desc else ""
            rec = skills.setdefault(
                name,
                {
                    "name": name,
                    "trigger": f"/{name}",
                    "scopes": [],
                    "path": str(p),
                    "summary": first_sentence,
                    "description": desc,
                },
            )
            rec["scopes"].append(scope)
            if scope == "workspace":
                rec["path"] = str(p)
                rec["summary"] = first_sentence
                rec["description"] = desc

    print(
        json.dumps(
            {"count": len(skills), "restricted_roots": restricted, "skills": list(skills.values())},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
