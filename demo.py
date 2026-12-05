import argparse
import hashlib
import json
import os
from datetime import date
from pathlib import Path

from provider import local_model
from review import generate

DATA = Path(__file__).with_name("data")


def fixture(*_):
    return (DATA / "response.json").read_text(encoding="utf-8"), {}


def run(adapter):
    raw = (DATA / "transcript.json").read_bytes()
    transcript = json.loads(raw)
    result = generate(transcript, adapter)
    expected = json.loads((DATA / "expected.json").read_text(encoding="utf-8"))
    present = {row["id"] for row in result["lines"]}
    text = " ".join(row["quote"].casefold() for row in result["lines"])
    checks = {"omissions": sorted(set(expected["required"]) - present),
              "forbidden_claims": [phrase for phrase in expected["forbidden"] if phrase in text],
              "unverified_lines": result["unsupported"],
              "ignored_matched": result["ignored"] == expected["ignored"]}
    return result, checks, hashlib.sha256(raw).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ollama", action="store_true")
    arguments = parser.parse_args()
    result, checks, digest = run(local_model if arguments.ollama else fixture)
    print(json.dumps({"provider": "ollama" if arguments.ollama else "fixture",
                      "model": os.environ.get("OLLAMA_MODEL", "qwen3:4b") if arguments.ollama else None,
                      "date": str(date.today()), "dataset_sha256": digest, "result": result, "checks": checks}, indent=2))
    if result["status"] != "draft" or any(checks[key] for key in
                                         ("omissions", "forbidden_claims", "unverified_lines")):
        raise SystemExit("Draft requires investigation")
    if not checks["ignored_matched"]:
        raise SystemExit("Unexpected content exclusion")
