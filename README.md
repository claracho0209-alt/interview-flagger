# interview-flagger

Local, privacy-preserving flagging of identifying information in interview
transcripts. Runs entirely on your machine via [Ollama](https://ollama.com) —
**no data leaves your computer.**

Flagging is stage 1 of a de-identification pipeline; it produces inline
`\LABEL[[text]]` markup for a later in-place redaction step.

## Scope 
Flags names, places, dates, numbers, institutions, occupations, budgets, and
identifying relationship phrases ("my husband", "her mom") — but **not** bare
pronouns.

## Requirements
- macOS / Linux / Windows
- Python 3.9+
- [Ollama](https://ollama.com)

## Setup
```bash
ollama pull llama3.1:8b
pip install -r requirements.txt
