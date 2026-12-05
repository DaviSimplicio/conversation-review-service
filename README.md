# Conversation Review Service

A support handover needs traceable facts, open questions and proposed next steps. This service produces an extractive draft and checks each line against the original synthetic conversation.

## Quick start

Use Python 3.14. Create a virtual environment and run the synthetic demonstration.

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
python -m demo
```

On macOS or Linux use `source .venv/bin/activate` to activate the environment.

## Example

The fixture returns three supported lines and ignores a message that tries to direct an unsupported refund. Every returned line includes its source message ID.

## Tests

```
python -m pytest -q
python -m ruff check .
```

## Limits

This is an extractive draft for a human reviewer. It identifies contradictions only in the explicit status format documented in the study notes. The default mode uses a synthetic recorded response.

For optional local model processing run `python -m demo --ollama`. Set `OLLAMA_URL` and `OLLAMA_MODEL` to use a different local configuration.
