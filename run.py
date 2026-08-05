"""Entry point: folder of .txt -> flagged .txt + .json (local Ollama, A+ scope)."""

import json
import argparse
from pathlib import Path

from llm_layer import (
    SYSTEM_PROMPT, flag_chunk_llm,
    chunk_by_turns, regex_flags, locate_llm_flags,
    merge, enforce_consistency, build_markup, build_json,
)


def flag_transcript(text, filename):
    all_flags = []
    chunks = chunk_by_turns(text)
    print(f"    {len(chunks)} chunk(s)")
    for chunk_text, offset in chunks:
        items = flag_chunk_llm(chunk_text, SYSTEM_PROMPT)
        all_flags.extend(locate_llm_flags(items, chunk_text, offset))
    all_flags.extend(regex_flags(text))
    located, unlocated = merge(all_flags)
    located = enforce_consistency(located)
    return build_markup(text, located), build_json(filename, text, located, unlocated)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    in_dir, out_dir = Path(args.input), Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(in_dir.glob("*.txt"))
    print(f"Found {len(files)} transcript(s).\n")

    for n, fp in enumerate(files, 1):
        out_txt = out_dir / f"{fp.stem}_flagged.txt"
        out_json = out_dir / f"{fp.stem}_flagged.json"
        if out_txt.exists() and out_json.exists():
            print(f"[{n}/{len(files)}] skip {fp.name} (done)")
            continue
        print(f"[{n}/{len(files)}] {fp.name}")
        text = fp.read_text(encoding="utf-8")
        markup, review = flag_transcript(text, fp.name)
        out_txt.write_text(markup, encoding="utf-8")
        out_json.write_text(json.dumps(review, indent=2, ensure_ascii=False),
                            encoding="utf-8")
        print(f"    -> {review['entity_count']} flags "
              f"({len(review['needs_review_unlocated'])} need review)\n")
    print("Done.")


if __name__ == "__main__":
    main()
