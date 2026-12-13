import pytest

from agent_handoff_protocol import Artifact, HandoffEnvelope, make_handoff
from agent_handoff_protocol.cli import main


def test_roundtrip():
    envelope = make_handoff(
        "planner",
        "writer",
        "Plan is ready",
        task="draft",
        artifacts=[Artifact("plan", content="steps")],
        trace_id="trace-1",
    )
    restored = HandoffEnvelope.from_json(envelope.to_json())
    assert restored.to_agent == "writer"
    assert restored.artifacts[0].name == "plan"
    assert restored.trace_id == "trace-1"


def test_validation():
    with pytest.raises(ValueError):
        make_handoff("same", "same", "summary")
    with pytest.raises(KeyError):
        HandoffEnvelope.from_dict({"from_agent": "a"})


def test_save_load(tmp_path):
    envelope = make_handoff("a", "b", "done", trace_id="t1")
    path = envelope.save(tmp_path / "handoff.json")
    assert HandoffEnvelope.load(path).summary == "done"


def test_cli(tmp_path, capsys):
    out = tmp_path / "h.json"
    assert (
        main(
            [
                "create",
                "--from-agent",
                "planner",
                "--to-agent",
                "writer",
                "--summary",
                "ready",
                "--artifact",
                "plan=steps",
                "--output",
                str(out),
            ]
        )
        == 0
    )
    assert main(["show", str(out)]) == 0
    assert '"to_agent": "writer"' in capsys.readouterr().out
