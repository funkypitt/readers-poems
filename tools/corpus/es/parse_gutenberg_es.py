#!/usr/bin/env python3
"""Parse Menéndez Pelayo's 'Las cien mejores poesías' (Gutenberg #65880) and specific gems from Ford (#41810)."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "/home/freedomfighter/code/readers-poems/tools")
from wikisource_helper import _cached_get, clean_poem_text

OUT_DIR = Path(__file__).resolve().parent


def parse_65880() -> dict[int, dict]:
    raw = _cached_get("https://www.gutenberg.org/cache/epub/65880/pg65880.txt")
    raw = raw.replace("\r\n", "\n").replace("\xad", "")
    start = raw.find("MARQUÉS DE SANTILLANA\n\n\n_1.")
    end = raw.find("\n\n\n\nNOTAS\n")
    if end == -1:
        end = raw.find("*** END OF THE PROJECT GUTENBERG")
    body = raw[start:end]

    lines = body.split("\n")
    current_author = "Marqués de Santillana"
    poems: dict[int, dict] = {}
    cur_num = None
    cur_title = ""
    cur_lines = []

    def flush():
        nonlocal cur_num, cur_title, cur_lines
        if cur_num is None:
            return
        # Drop leading blank lines and any wrapped italicized subtitle line `_de don Pedro Girón..._`
        idx = 0
        while idx < len(cur_lines) and not cur_lines[idx].strip():
            idx += 1
        while idx < len(cur_lines):
            s0 = cur_lines[idx].strip()
            if s0.startswith("_") and s0.endswith("_") and (idx + 1 < len(cur_lines) and not cur_lines[idx + 1].strip()):
                cur_title = (cur_title + " " + s0.strip("_").strip()).strip()
                idx += 1
                while idx < len(cur_lines) and not cur_lines[idx].strip():
                    idx += 1
            else:
                break

        out_lines = []
        prev_blank = True
        for ln in cur_lines[idx:]:
            if not ln.strip():
                if not prev_blank:
                    out_lines.append("")
                    prev_blank = True
                continue
            lead = len(ln) - len(ln.lstrip(" "))
            txt = ln.strip()
            if txt in ("FIN", "INVOCACIÓN", "(HABLA LA MUERTE)", "(RESPONDE EL MAESTRE)", "ORACIÓN", "CABO"):
                continue
            txt = re.sub(r"\[\d+\]", "", txt)
            txt = txt.replace("_", "")
            txt = re.sub(r"--+", "—", txt)
            if lead == 6 and not prev_blank and out_lines:
                out_lines.append("")
            out_lines.append(txt)
            prev_blank = False

        text = clean_poem_text("\n".join(out_lines))
        vlines = [l for l in text.split("\n") if l.strip()]
        poems[cur_num] = {
            "num": cur_num,
            "raw_author": current_author,
            "raw_title": cur_title,
            "line_count": len(vlines),
            "text": text,
        }

    i = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        m = re.match(r"^_(\d+)\.\s*(.*?)_?$", s)
        if m:
            flush()
            cur_num = int(m.group(1))
            t = m.group(2).replace("_", "").strip()
            if t.endswith("."):
                t = t[:-1].strip()
            cur_title = t
            cur_lines = []
            i += 1
            continue
        if (
            s
            and s == s.upper()
            and any(c.isalpha() for c in s)
            and not s.startswith("_")
            and not s.startswith("—")
            and not s.startswith("--")
            and len(s) < 60
            and i >= 2
            and not lines[i - 1].strip()
            and not lines[i - 2].strip()
            and any(re.match(r"^_\d+\.", lines[j].strip()) for j in range(i + 1, min(len(lines), i + 6)))
        ):
            flush()
            cur_num = None
            current_author = s
            i += 1
            continue

        if cur_num is not None:
            cur_lines.append(ln)
        i += 1

    flush()
    return poems


def extract_from_41810(start_heading: str, end_marker: str) -> str:
    raw = _cached_get("https://www.gutenberg.org/cache/epub/41810/pg41810.txt")
    raw = raw.replace("\r\n", "\n").replace("\xad", "")
    # Search after INTRODUCTION (body starts at {p. 3})
    body_start = raw.find("{p. 3}")
    if body_start == -1:
        body_start = 90000
    s_idx = raw.find(start_heading, body_start)
    if s_idx == -1:
        raise ValueError(f"41810 heading not found: {start_heading}")
    s_idx += len(start_heading)
    e_idx = raw.find(end_marker, s_idx)
    if e_idx == -1:
        raise ValueError(f"41810 end_marker not found: {end_marker}")
    chunk = raw[s_idx:e_idx]
    out_lines = []
    prev_blank = True
    for ln in chunk.split("\n"):
        # Remove {p. 123} and right-margin line numbers
        ln = re.sub(r"\{p\.\s*\d+\}", "", ln)
        ln = re.sub(r"\s{4,}\d{1,3}\s*$", "", ln)
        if not ln.strip():
            if not prev_blank:
                out_lines.append("")
                prev_blank = True
            continue
        s = ln.strip()
        if re.match(r"^[IVX]+\.?$", s):
            continue
        lead = len(ln) - len(ln.lstrip(" "))
        # In 41810, stanza openings have 4 leading spaces, regular lines have 2 leading spaces
        if lead == 4 and not prev_blank and out_lines:
            out_lines.append("")
        s = s.replace("_", "")
        s = re.sub(r"--+", "—", s)
        out_lines.append(s)
        prev_blank = False
    return clean_poem_text("\n".join(out_lines))


if __name__ == "__main__":
    p65 = parse_65880()
    print(f"#55 lines={p65[55]['line_count']}, #100 lines={p65[100]['line_count']}")
