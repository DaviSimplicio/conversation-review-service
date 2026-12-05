import json

import pytest

from demo import DATA, fixture, run
from provider import ProviderFailure
from review import generate


def transcript():
    return json.loads((DATA / "transcript.json").read_text(encoding="utf-8"))


def test_offline_transcript_matches_annotated_requirements():
    result, checks, _ = run(fixture)
    assert result["status"] == "draft"
    assert checks == {"omissions": [], "forbidden_claims": [], "unverified_lines": [], "ignored_matched": True}


def test_empty_transcript_is_rejected():
    with pytest.raises(ValueError, match="nonempty"):
        generate([], fixture)


def test_valid_shape_with_invented_claim_is_rejected():
    payload = {"lines": [{"id": "m1", "kind": "fact", "quote": "Refund approved."}]}
    outcome = generate(transcript(), lambda *_: (json.dumps(payload), {}))
    assert outcome["status"] == "review"
    assert outcome["lines"] == []
    assert outcome["unsupported"] == [0]


def test_conflicting_statuses_and_invalid_output():
    rows = [{"id": "a", "speaker": "Caller", "text": "Status order: open."},
            {"id": "b", "speaker": "Operator", "text": "Status order: closed."}]
    assert generate(rows, lambda *_: ('{"lines":[]}', {}))["conflicts"] == ["order"]
    assert generate(rows, lambda *_: ("{", {}))["status"] == "invalid_output"


def test_provider_timeout_and_data_minimization():
    def waiting(prompt, _):
        assert all("speaker" not in item for item in prompt[1])
        assert all(item["id"] != "m4" for item in prompt[1])
        raise ProviderFailure("provider_timeout")

    assert generate(transcript(), waiting)["status"] == "provider_timeout"
