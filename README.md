# agent-handoff-protocol

Typed multi-agent handoff envelope carrying context summaries, artifacts, and trace IDs between agents.
A Python package for agentic AI systems and MCP servers that runs locally, with a test suite designed to pass completely offline.

## Problem

Ad-hoc handoffs lose provenance: who sent what, which task, and which artifacts belong together. This envelope makes transfers explicit, validated, and replayable.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Create a handoff:

```bash
agent-handoff-protocol create --from-agent planner --to-agent writer --summary "Plan ready" --artifact plan=steps --output handoff.json
```

3. Inspect it:

```bash
agent-handoff-protocol show handoff.json
```

## Architecture

`HandoffEnvelope` validates distinct sender/receiver and carries task, summary, artifacts (name/kind/content/uri), trace ID, metadata, timestamps, and a UUID. JSON round-trips preserve the contract.

## Usage

```python
from agent_handoff_protocol import Artifact, make_handoff

envelope = make_handoff(
    "planner", "writer", "Plan ready", artifacts=[Artifact("plan", content="steps")]
)
print(envelope.to_json())
```

CLI commands: `create --from-agent A --to-agent B --summary TEXT [--task TEXT] [--artifact name=content] [--output PATH]` and `show FILE`.

## License

Apache-2.0. See [LICENSE](LICENSE).
