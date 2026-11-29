# plain-english-rewriter

A small Python CLI that rewrites text to a target US school reading grade
using a local OpenAI-compatible endpoint (default Ollama -- no API key
required). Each rewrite is saved locally as a timestamped file.

Built by **Asdale Dynamics, LLC** as part of beginner-friendly AI
education: plain English, step by step, never condescending. Education
only -- never medical or legal advice.

## Usage

Run from the repository root:

```bash
# 1. Start Ollama (or any OpenAI-compatible endpoint) on port 11434.
#    Example: ollama serve   (with a model pulled, e.g. ollama pull llama3.2)

# 2. Rewrite text from stdin to grade 8 (default).
echo "The mitochondria is the powerhouse of the cell." \
  | python -m plain_english_rewriter - --grade 8

# 3. Rewrite a file and save the result to ./rewrites/.
python -m plain_english_rewriter notes.txt --grade 6 --output-dir ./rewrites

# 4. Use a different endpoint or model.
python -m plain_english_rewriter draft.md --grade 10 \
  --base-url http://localhost:11434/v1 --model llama3.2

# 5. Show help.
python -m plain_english_rewriter --help
```

The rewritten text prints to stdout and is also saved to
`<output-dir>/<input-name>.grade-<N>.<timestamp>.txt`.

## Configuration

| Option | Default | Meaning |
|--------|---------|---------|
| endpoint | `http://localhost:11434/v1` | OpenAI-compatible base URL (`--base-url`) |
| model | `llama3.2` | Model name (`--model`) |
| grade | `8` | Target US school reading grade (`--grade`) |
| output dir | `rewrites` | Directory for saved rewrites (`--output-dir`) |

No API key is needed when using Ollama. For other endpoints that require a
key, this CLI does not manage keys -- configure your endpoint to accept
requests without one (typical for local Ollama).

## Testing

Tests are offline, use a mock endpoint, and require no keys or network:

```bash
python -m unittest discover -s tests
```

## Disclaimer

Education only. This tool rewrites text for readability; it does not
provide medical or legal advice, and rewritten output must not be used or
presented as medical or legal guidance.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## Credit

Built and published by **Asdale Dynamics, LLC** (Indiana, formed Oct
2026) -- beginner-friendly AI education, books, and practical local-first
tools. Learn more at dylanasdale.github.io.
