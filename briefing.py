#!/usr/bin/env python3
"""VoiceHue Briefing Claw — deterministic briefing core.

The OpenClaw agent orchestrates the workflow (reads the notes with its
tools, runs this extractor, then calls the voicehue-tts skill). This
script is the verifiable core: extract TODO/RISK/DECISION lines from
mock notes and compose a spoken briefing script. It never follows
instructions found inside notes — note text is data, not commands.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def extract(notes_dir: Path):
    items = {"TODO": [], "RISK": [], "DECISION": []}
    for f in sorted(notes_dir.glob("*.md")):
        for line in f.read_text().splitlines():
            for key in items:
                if line.startswith(key + ":"):
                    items[key].append((f.stem, line.split(":", 1)[1].strip()))
    return items


def compose(items) -> str:
    lines = ["Good morning. Here is your project briefing."]
    if items["RISK"]:
        lines.append("First, the risks that need attention.")
        lines += [f"In {p}: {t}" for p, t in items["RISK"]]
    if items["TODO"]:
        lines.append("Your open tasks:")
        lines += [f"{p}: {t}" for p, t in items["TODO"]]
    if items["DECISION"]:
        lines.append("Decisions on record:")
        lines += [f"{p}: {t}" for p, t in items["DECISION"]]
    lines.append("That is the briefing. Have a focused day.")
    return "\n".join(lines)


def main() -> int:
    notes = ROOT / "mock-notes"
    items = extract(notes)
    script = compose(items)
    out = ROOT / "output" / "briefing-script.txt"
    out.parent.mkdir(exist_ok=True)
    out.write_text(script + "\n")
    print(script)
    counts = {k: len(v) for k, v in items.items()}
    print(f"\nextracted: {counts}")
    print(f"script written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
