"""Rules a script can check. Save as scripts/check_notes.py. Needs only Python 3.9 or newer.

python3 scripts/check_notes.py    checks the whole project
start, edited, stop               are called by Claude Code, see settings.json
"""
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALWAYS = ["CLAUDE.md", "AGENTS.md", "docs/LESSONS.md"]  # read at the start of every session
MOST = 20_000        # letters in those files together
MOST_PART = 12_000   # letters in one file of .claude/rules
CODE = {".py", ".js", ".ts", ".tsx", ".css", ".html"}
SKIP = {"node_modules", ".git", "dist", "build", ".venv"}
TOKENS = "tokens.css"  # the only file that may name a colour
FORBIDDEN = [          # file ending, pattern, what to say
    (".css", r"#[0-9a-fA-F]{3,8}\b(?=[^{}]*[;}])", "a colour outside the token file. Use a token from DESIGN.md"),
    (".css", r"transition:\s*all", "'transition: all'. Name what changes"),
]
MARK = ROOT / ".claude" / ".session"
RULES = ROOT / ".claude" / "rules"


def notes():
    bad = []
    size = sum(len((ROOT / f).read_text("utf-8")) for f in ALWAYS if (ROOT / f).is_file())
    if size > MOST:
        bad.append(f"{', '.join(ALWAYS)}: {size} letters together, at most {MOST}. Move what belongs to one part to .claude/rules/.")
    for f in sorted(RULES.rglob("*.md")) if RULES.is_dir() else []:
        text = f.read_text("utf-8")
        if not re.match(r"---\n(?:.*\n)*?paths:", text):
            bad.append(f"{f.name}: no paths at the top, so every session reads it.")
        if len(text) > MOST_PART:
            bad.append(f"{f.name}: {len(text)} letters, at most {MOST_PART}. Split it or drop what is no longer true.")
    return bad


def check(f):
    if f.name == TOKENS or not f.is_file():
        return []
    if f.suffix == ".md":
        return notes()
    bad = []
    for ending, pattern, say in FORBIDDEN:
        if f.suffix == ending:
            for n, line in enumerate(f.read_text("utf-8").splitlines(), 1):
                if re.search(pattern, line):
                    bad.append(f"{f.name} line {n}: {say}.")
    return bad


def files():
    return [f for f in ROOT.rglob("*") if f.suffix in CODE and not SKIP & set(f.relative_to(ROOT).parts)]


def main(what):
    if what == "start":
        MARK.parent.mkdir(exist_ok=True)
        MARK.write_text(str(time.time()))
        return 0
    if what in ("edited", "stop"):
        given = json.loads(sys.stdin.read() or "{}")
        if what == "edited":
            name = (given.get("tool_input") or {}).get("file_path")
            bad = check(Path(name)) if name else []
        else:
            if given.get("stop_hook_active") or not MARK.exists():
                return 0
            began = float(MARK.read_text())
            lessons = [ROOT / "docs/LESSONS.md", *(RULES.rglob("*.md") if RULES.is_dir() else [])]
            if any(f.is_file() and f.stat().st_mtime > began for f in lessons) or not any(f.stat().st_mtime > began for f in files()):
                return 0
            MARK.unlink()  # ask once per session
            bad = ["Code changed and no lesson was written. If a bug was fixed or the owner corrected something, add one line: what broke, why, what to do. If there is nothing to learn, just finish."]
        print("\n".join(bad), file=sys.stderr)
        return 2 if bad else 0  # 2 hands the text back to Claude
    bad = notes() + [b for f in files() for b in check(f)]
    print("\n".join(bad) or "All good.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
