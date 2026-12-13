"""Typed multi-agent handoff envelopes."""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Artifact:
    name: str
    kind: str = "text"
    content: str = ""
    uri: str = ""

    def to_dict(self):
        return {"name": self.name, "kind": self.kind, "content": self.content, "uri": self.uri}

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=str(data.get("name", "")),
            kind=str(data.get("kind", "text")),
            content=str(data.get("content", "")),
            uri=str(data.get("uri", "")),
        )


@dataclass(frozen=True, slots=True)
class HandoffEnvelope:
    from_agent: str
    to_agent: str
    summary: str
    task: str = ""
    artifacts: tuple[Artifact, ...] = ()
    trace_id: str = ""
    metadata: dict = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    envelope_id: str = field(default_factory=lambda: uuid.uuid4().hex)

    def __post_init__(self):
        if not self.from_agent:
            raise ValueError("from_agent is required")
        if not self.to_agent:
            raise ValueError("to_agent is required")
        if self.from_agent == self.to_agent:
            raise ValueError("from_agent and to_agent must differ")

    def to_dict(self):
        return {
            "envelope_id": self.envelope_id,
            "trace_id": self.trace_id,
            "from_agent": self.from_agent,
            "to_agent": self.to_agent,
            "task": self.task,
            "summary": self.summary,
            "artifacts": [a.to_dict() for a in self.artifacts],
            "metadata": dict(self.metadata),
            "created_at": self.created_at,
        }

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data):
        return cls(
            from_agent=str(data["from_agent"]),
            to_agent=str(data["to_agent"]),
            summary=str(data.get("summary", "")),
            task=str(data.get("task", "")),
            artifacts=tuple(Artifact.from_dict(a) for a in data.get("artifacts") or []),
            trace_id=str(data.get("trace_id", "")),
            metadata=dict(data.get("metadata") or {}),
            created_at=float(data.get("created_at", time.time())),
            envelope_id=str(data.get("envelope_id") or uuid.uuid4().hex),
        )

    @classmethod
    def from_json(cls, text):
        return cls.from_dict(json.loads(text))

    def save(self, path):
        Path(path).write_text(self.to_json(), encoding="utf-8")
        return Path(path)

    @classmethod
    def load(cls, path):
        return cls.from_json(Path(path).read_text(encoding="utf-8"))


def make_handoff(from_agent, to_agent, summary, task="", artifacts=(), trace_id="", metadata=None):
    return HandoffEnvelope(
        from_agent=from_agent,
        to_agent=to_agent,
        summary=summary,
        task=task,
        artifacts=tuple(artifacts),
        trace_id=trace_id or uuid.uuid4().hex,
        metadata=dict(metadata or {}),
    )
