# STATUS

## What was built

`plain-english-rewriter` -- a small, local-first Python CLI that rewrites
text to a configurable US school reading grade using an OpenAI-compatible
endpoint (default Ollama at http://localhost:11434/v1, no API key).
Rewritten text is printed to stdout and saved locally as a timestamped
file (`<input>.grade-<N>.<timestamp>.txt` in `--output-dir`, default
`./rewrites`). Education only -- never medical or legal advice.

## Files

- `idea.md` -- product idea and VERDICT: BUILD
- `plain_english_rewriter/__init__.py` -- package marker (version 1.0.0)
- `plain_english_rewriter/core.py` -- prompt building, endpoint call, local save
- `plain_english_rewriter/cli.py` -- argparse CLI (`python -m plain_english_rewriter`)
- `plain_english_rewriter/__main__.py` -- module entry point
- `tests/test_rewriter.py` -- 7 offline tests using a mock HTTP endpoint (no keys, no network)
- `README.md` -- usage with copy-paste commands, config, testing, disclaimer, license, credit
- `LICENSE` -- MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `STATUS.md` -- this file

## How to run

```bash
# From the repository root, with Ollama running on localhost:11434:
echo "Some complex text to simplify." \
  | python3 -m plain_english_rewriter - --grade 8

# Or rewrite a file:
python3 -m plain_english_rewriter notes.txt --grade 6 --output-dir ./rewrites

# Help:
python3 -m plain_english_rewriter --help
```

Requires Python 3.10+ (stdlib only; no `pip install` needed).

## Verification results

- `python3 -m unittest discover -s tests -v` -> 7 tests, 7 OK (mock endpoint; covers happy path, HTTP 500, bad JSON, message building, file saving, end-to-end rewrite, CLI stdin-to-stdout-plus-file)
- `python3 -m plain_english_rewriter --help` -> runs offline, exits 0
- No stubs, TODOs, or placeholder content in any file
- No .github/workflows files; no secrets, API keys, or personal data
- LICENSE copyright line is exactly: Copyright (c) 2026 Asdale Dynamics, LLC
- README credits Asdale Dynamics, LLC

## Known gaps

- Requires a running OpenAI-compatible endpoint (Ollama default); no bundled model
- No packaging/distribution (no pyproject.toml/setup.py); run from source with `python3 -m`
- Single-turn rewrite only; no batch mode or interactive mode
- Grade targeting depends on the model; no built-in readability scoring

## Credit

Built and published by Asdale Dynamics, LLC (Indiana, formed Oct 2026).
