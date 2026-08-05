"""Local LLM call via Ollama, with a second 'what did you miss?' pass."""

import json
import re
import ollama

MODEL = "qwen2.5:14b"


def _parse(raw):
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.MULTILINE).strip()
    try:
        data = json.loads(raw)
    except Exception:
        return []
    if isinstance(data, dict):
        for v in data.values():
            if isinstance(v, list):
                return v
        return [data]
    return data if isinstance(data, list) else []


def _chat(messages):
    resp = ollama.chat(
        model=MODEL,
        messages=messages,
        options={"temperature": 0.0},
        format="json",
    )
    return _parse(resp["message"]["content"])


def flag_chunk_llm(text, system_prompt, retries=3):
    """Two-pass extraction: initial pass, then a 'find what you missed' pass."""
    first = []
    for attempt in range(retries):
        try:
            first = _chat([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Transcript chunk:\n\n{text}"},
            ])
            break
        except Exception as e:
            print(f"    LLM pass-1 retry {attempt+1}/{retries}: {e}")
    else:
        print("    LLM pass-1 failed; regex-only for this chunk.")
        return []

    # Second pass: show what was found, ask for anything missed.
    try:
        already = json.dumps(first, ensure_ascii=False)
        second = _chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content":
                f"Transcript chunk:\n\n{text}\n\n"
                f"You already found these entities:\n{already}\n\n"
                f"Now find EVERY identifier you MISSED — especially personal names, "
                f"ages, places, and public figures. Return ONLY the NEW ones you "
                f"missed, as a JSON array in the same format. If none, return []."},
        ])
    except Exception as e:
        print(f"    LLM pass-2 skipped: {e}")
        second = []

    # Combine, de-duplicating on (text, label)
    combined, seen = [], set()
    for item in list(first) + list(second):
        if not isinstance(item, dict):
            continue
        key = (str(item.get("text", "")).strip().lower(), item.get("label", ""))
        if key[0] and key not in seen:
            seen.add(key)
            combined.append(item)
    return combined
