"""Local LLM call via Ollama."""

import json
import re
import ollama

MODEL = "llama3.1:8b"   # swap to "qwen2.5:7b" to compare


def flag_chunk_llm(text, system_prompt, retries=3):
    for attempt in range(retries):
        try:
            resp = ollama.chat(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Transcript chunk:\n\n{text}"},
                ],
                options={"temperature": 0.0},
                format="json",
            )
            raw = resp["message"]["content"].strip()
            raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.MULTILINE).strip()
            data = json.loads(raw)
            if isinstance(data, dict):
                for v in data.values():
                    if isinstance(v, list):
                        data = v
                        break
                else:
                    data = [data]
            return data if isinstance(data, list) else []
        except Exception as e:
            print(f"    LLM retry {attempt+1}/{retries}: {e}")
    print("    LLM failed on this chunk; continuing with regex-only for it.")
    return []
