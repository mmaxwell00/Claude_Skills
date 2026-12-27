#!/usr/bin/env python3
"""Check every skill in skills/ and build the files people download.

    python scripts/skills.py build    check, then refresh README.md, downloads/ and marketplace.json
    python scripts/skills.py check    check only; fails if the built files are out of date

Standard library only.
"""
import io
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS, OUT = ROOT / "skills", ROOT / "downloads"
MARKET = ROOT / ".claude-plugin" / "marketplace.json"
README = ROOT / "README.md"
RAW = "https://github.com/mmaxwell00/Claude_Skills/raw/main/downloads"
TABLE = re.compile(r"(<!-- skills:start[^\n]*-->\n).*?(<!-- skills:end -->)", re.S)
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
SECRETS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{30,})",
    "API key": r"\bsk-[A-Za-z0-9_-]{20,}",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
}
PIPE_TO_SHELL = re.compile(r"\b(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(ba|z)?sh\b")


def field(front, key):
    m = re.search(rf"^{key}:[ \t]*(.+)$", front, re.M)
    v = m.group(1).strip() if m else ""
    if v[:1] == '"' and v[-1:] == '"':
        try:
            return json.loads(v)
        except ValueError:
            return ""
    return v.strip("'")


def check(folder):
    errors, md = [], folder / "SKILL.md"
    if not md.is_file():
        return "", ["SKILL.md is missing"]
    m = re.match(r"---\n(.*?)\n---\n", md.read_text(encoding="utf-8"), re.S)
    front = m.group(1) if m else ""
    name, desc = field(front, "name"), field(front, "description")
    if name != folder.name:
        errors.append(f"name '{name}' must match the folder name")
    if not NAME.fullmatch(name) or len(name) > 64:
        errors.append("name must be lowercase words joined by hyphens, 64 characters at most")
    if not desc or len(desc) > 1024 or "<" in desc or ">" in desc:
        errors.append("description must be on one line, 1-1024 characters, with no angle brackets")
    for f in sorted(folder.rglob("*")):
        rel = f.relative_to(folder)
        if f.is_symlink():
            errors.append(f"{rel}: links are not allowed")
        elif f.is_file():
            if f.name.startswith(".env"):
                errors.append(f"{rel}: environment files are not allowed")
            text = f.read_text(encoding="utf-8", errors="ignore")
            errors += [f"{rel}: possible {k}" for k, p in SECRETS.items() if re.search(p, text)]
            if PIPE_TO_SHELL.search(text):
                errors.append(f"{rel}: downloads code and runs it directly")
    return desc, errors


def package(folder):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for f in sorted(p for p in folder.rglob("*") if p.is_file()):
            info = zipfile.ZipInfo(f.relative_to(SKILLS).as_posix(), (2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes())
    return buf.getvalue()


def readme(plugins):
    rows = ["| Skill | What it does | Download |", "|---|---|---|"]
    for p in plugins:
        n, d = p["name"], p["description"].replace("|", "\\|")
        rows.append(f"| [{n}](skills/{n}/SKILL.md) | {d} | [Download]({RAW}/{n}.skill) |")
    text, count = TABLE.subn(lambda m: m[1] + "\n".join(rows) + "\n" + m[2],
                             README.read_text(encoding="utf-8"))
    if count != 1:
        sys.exit("README.md needs one skills:start and skills:end marker pair")
    return text.encode()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("build", "check"):
        sys.exit(__doc__)
    want, plugins, failed = {}, [], False
    for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        desc, errors = check(folder)
        for e in errors:
            print(f"FAIL {folder.name}: {e}")
        failed |= bool(errors)
        if not errors:
            print(f"ok   {folder.name}")
            want[OUT / f"{folder.name}.skill"] = package(folder)
            plugins.append({"name": folder.name, "description": desc, "source": "./",
                            "strict": False, "skills": [f"./skills/{folder.name}"]})
    if failed:
        sys.exit(1)
    want[MARKET] = (json.dumps({
        "name": "mark-claude-skills",
        "owner": {"name": "Mark Maxwell"},
        "metadata": {"description": "Shared Claude skills"},
        "plugins": plugins}, indent=2) + "\n").encode()
    want[README] = readme(plugins)
    old = [p for p in OUT.glob("*.skill") if p not in want]
    stale = old + [p for p, b in want.items() if not p.is_file() or p.read_bytes() != b]
    if mode == "check" and stale:
        for p in stale:
            print(f"FAIL out of date: {p.relative_to(ROOT).as_posix()}")
        sys.exit("Run: python scripts/skills.py build")
    if mode == "build":
        for p in old:
            p.unlink()
        for p, b in want.items():
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(b)


main()
