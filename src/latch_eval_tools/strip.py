"""Strip answer-bearing material from eval files before an agent-side tool sees them.

Eval files carry the task text and the data location, but also the grader configuration (the answer, tolerances), a
free-text ``notes`` field that may spell out the expected answer and the traps, and a ``metadata`` block that can hold
the graded result (for example ``graded_biological_result``). None of that belongs in an agent's image, command line or
mounted workspace. The allow-list below is what an agent-side tool may keep; everything else is dropped, so a field
added to the eval format later is dropped by default.

Usage::

    python -m latch_eval_tools.strip evals/qc/foo.json evals/dr/bar.json --out stripped/
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

AGENT_VISIBLE_FIELDS = (
    "id",
    "task",
    "data_node",
    "timeout",
    "download_timeout",
    "agent_timeout",
)


def strip_eval_for_agent(eval_data: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of ``eval_data`` that holds only the fields in ``AGENT_VISIBLE_FIELDS``."""
    missing = [f for f in ("id", "task") if f not in eval_data]
    if missing:
        raise ValueError(f"eval is missing required fields: {missing}")
    return {k: eval_data[k] for k in AGENT_VISIBLE_FIELDS if k in eval_data}


def strip_eval_file(src: str | Path, dst: str | Path) -> Path:
    """Write the stripped form of the eval file ``src`` to ``dst`` and return ``dst``."""
    src, dst = Path(src), Path(dst)
    stripped = strip_eval_for_agent(json.loads(src.read_text(encoding="utf-8")))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(stripped, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dst


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m latch_eval_tools.strip",
        description="Write agent-visible copies of eval files (id, task, data_node, timeouts only).",
    )
    parser.add_argument("evals", nargs="+", type=Path, help="eval JSON files")
    parser.add_argument("--out", required=True, type=Path, help="output directory")
    args = parser.parse_args(argv)
    seen: set[str] = set()
    for src in args.evals:
        if src.name in seen:
            parser.error(f"two inputs share the file name {src.name}; they would overwrite each other")
        seen.add(src.name)
        print(strip_eval_file(src, args.out / src.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
