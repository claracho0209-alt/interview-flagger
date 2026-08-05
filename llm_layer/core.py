"""Chunking, regex layer, merging, consistency, offset-stitching, output."""

import re
from dataclasses import dataclass, asdict
from .schema import TAGS

REGEX_PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "PHONE": r"\(?\b\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b|\+?1[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
    "SSN_OR_ID": r"\b\d{3}-\d{2}-\d{4}\b|\b\d{9}\b",
    "USERNAME_HANDLE_URL": r"(?:https?://|www\.)\S+|@[A-Za-z0-9_]{2,}",
    "LOC_ZIP": r"\b\d{5}(?:-\d{4})?\b",
}

STOP_LIST = {
    "rice", "telephone", "attic", "an ocean", "this coast", "the coast",
    "dawn", "twelve feet", "church", "the church", "refugee camp", "ice house",
    "the boat and the eleven days", "cajun boats, vietnamese boats",
    "uniforms", "sewing",
    "my people", "your people", "the young ones", "six of us", "six kids",
    "most people", "everybody", "my father's generation",
    "three fingers", "coal", "this mountain",
}


@dataclass
class Flag:
    text: str
    label: str
    subcategory: str
    start: int
    end: int
    source: str


def regex_flags(text):
    out = []
    for label, pat in REGEX_PATTERNS.items():
        for m in re.finditer(pat, text):
            out.append(Flag(m.group(), label, "", m.start(), m.end(), "regex"))
    return out


TURN_RE = re.compile(r"(?im)^\s*[A-Za-z][A-Za-z _-]*:")


def chunk_by_turns(text, max_chars=1500):
    idxs = [m.start() for m in TURN_RE.finditer(text)]
    if not idxs:
        idxs = [0]
    if idxs[0] != 0:
        idxs = [0] + idxs
    spans = []
    for i, s in enumerate(idxs):
        e = idxs[i + 1] if i + 1 < len(idxs) else len(text)
        spans.append((s, e))
    chunks, cur_start, cur_end = [], None, None
    for s, e in spans:
        if cur_start is None:
            cur_start, cur_end = s, e
        elif (e - cur_start) <= max_chars:
            cur_end = e
        else:
            chunks.append((text[cur_start:cur_end], cur_start))
            cur_start, cur_end = s, e
    if cur_start is not None:
        chunks.append((text[cur_start:cur_end], cur_start))
    return chunks


def _find_span(needle, haystack, start_from=0):
    idx = haystack.find(needle, start_from)
    if idx != -1:
        return idx, idx + len(needle)
    low_h, low_n = haystack.lower(), needle.lower()
    idx = low_h.find(low_n, start_from)
    if idx == -1:
        idx = low_h.find(low_n)
    if idx != -1:
        return idx, idx + len(needle)
    if "," in needle:
        head = needle.split(",")[0].strip()
        if head:
            idx = low_h.find(head.lower(), start_from)
            if idx == -1:
                idx = low_h.find(head.lower())
            if idx != -1:
                return idx, idx + len(head)
    return -1, -1


def locate_llm_flags(llm_items, chunk_text, chunk_offset):
    out = []
    cursor = {}
    for item in llm_items:
        t = (item.get("text") or "").strip()
        label = item.get("label", "")
        if not t or label not in TAGS:
            continue
        if t.lower() in STOP_LIST:
            continue
        start_from = cursor.get(t.lower(), 0)
        s, e = _find_span(t, chunk_text, start_from)
        if s == -1:
            out.append(Flag(t, label, "", -1, -1, "llm"))
            continue
        cursor[t.lower()] = e
        actual = chunk_text[s:e]
        out.append(Flag(actual, label, "",
                        chunk_offset + s, chunk_offset + e, "llm"))
    return out


def merge(flags):
    regex_labels = set(REGEX_PATTERNS.keys())
    located = [f for f in flags if f.start != -1]
    unlocated = [f for f in flags if f.start == -1]
    kept = []
    for f in sorted(located, key=lambda x: (x.start, -(x.end - x.start))):
        overlap = False
        for g in list(kept):
            if not (f.end <= g.start or f.start >= g.end):
                if f.label in regex_labels and g.source == "llm":
                    kept.remove(g)
                    break
                overlap = True
                break
        if not overlap:
            kept.append(f)
    seen, unique = set(), []
    for f in sorted(kept, key=lambda x: x.start):
        key = (f.start, f.end, f.label)
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique, unlocated


def enforce_consistency(flags):
    from collections import Counter, defaultdict
    votes = defaultdict(Counter)
    for f in flags:
        votes[f.text.lower()][f.label] += 1
    winner = {t: c.most_common(1)[0][0] for t, c in votes.items()}
    for f in flags:
        f.label = winner[f.text.lower()]
    return flags


def build_markup(text, flags):
    out = text
    for f in sorted(flags, key=lambda x: x.start, reverse=True):
        if f.start == -1:
            continue
        out = out[:f.start] + f"\\{f.label}[[" + out[f.start:f.end] + "]]" + out[f.end:]
    return out


def build_json(filename, text, flags, unlocated):
    return {
        "file": filename,
        "entity_count": len([f for f in flags if f.start != -1]),
        "entities": [asdict(f) for f in sorted(flags, key=lambda x: x.start)
                     if f.start != -1],
        "needs_review_unlocated": [asdict(f) for f in unlocated],
        "text": text,
    }
