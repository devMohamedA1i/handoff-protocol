"""CLI for agent-handoff-protocol."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import Artifact, HandoffEnvelope, make_handoff


def build_parser():
    p = argparse.ArgumentParser(
        prog="agent-handoff-protocol", description="Create and inspect agent handoff envelopes."
    )
    sub = p.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="create a handoff envelope")
    create.add_argument("--from-agent", required=True)
    create.add_argument("--to-agent", required=True)
    create.add_argument("--summary", required=True)
    create.add_argument("--task", default="")
    create.add_argument("--artifact", action="append", default=[], help="artifact name=content")
    create.add_argument("--output", "-o", type=Path)
    show = sub.add_parser("show", help="print an envelope file")
    show.add_argument("file", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "show":
            print(HandoffEnvelope.load(args.file).to_json())
            return 0
        artifacts = []
        for raw in args.artifact:
            name, _, content = raw.partition("=")
            artifacts.append(Artifact(name=name, content=content))
        envelope = make_handoff(args.from_agent, args.to_agent, args.summary, args.task, artifacts)
        if args.output:
            envelope.save(args.output)
            print(f"wrote {args.output}")
        else:
            print(envelope.to_json())
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
