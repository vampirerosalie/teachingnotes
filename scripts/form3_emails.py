"""Apply approved Form 3 Email 1 pages to the five verified 2027 masters.

The layout file contains only typeset lines in the original embedded fonts.
The underlying Drive copies, the Library URLs and all other lessons stay intact.
These masters use a single classic cross-reference table. Check both file
hashes so a new edition cannot accidentally receive an older page layout.
"""
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
import zlib


def typeset(lines):
    parts = []
    for font, size, x, y, value in lines:
        value = value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        parts.append(f"BT /{font} {size} Tf 1 0 0 1 {x} {y} Tm ({value}) Tj ET\n")
    return "".join(parts).encode("ascii")


def render(master, layout):
    if sha256(master).hexdigest() != layout["source_sha256"]:
        raise ValueError("Source edition changed")
    offset = int(master.rsplit(b"startxref", 1)[1].split()[0])
    index, trailer = master[offset:].split(b"trailer", 1)
    header, subsection, *refs = index.rstrip().splitlines()
    if header != b"xref" or subsection != f"0 {len(refs)}".encode():
        raise ValueError("Unexpected PDF index")
    positions = [int(row[:10]) for row in refs]
    replacements = {}
    for page in layout["pages"]:
        number = page["object"]
        start = positions[number]
        end = master.index(b"endobj", start) + 6
        body = master[start:end]
        desc, encoded = body.split(b"stream\n", 1)
        size = int(re.search(rb"/Length\s+(\d+)", desc)[1])
        encoded = encoded[:size]
        if b"/ASCII85Decode" in desc:
            encoded = base64.a85decode(encoded, adobe=True)
        stream = zlib.decompress(encoded)
        for first, last, lines in reversed(page["edits"]):
            stream = stream[:first] + typeset(lines) + stream[last:]
        prefix = f"{number} 0 obj\n<< /Length {len(stream)} >>\nstream\n"
        replacements[start] = (end, prefix.encode() + stream + b"\nendstream\nendobj")
    output = bytearray()
    cursor = 0
    for start, (end, updated) in sorted(replacements.items()):
        output.extend(master[cursor:start])
        output.extend(updated)
        shift = len(updated) - (end - start)
        for i, pos in enumerate(positions):
            if pos > start:
                refs[i] = f"{int(refs[i][:10]) + shift:010d}".encode() + refs[i][10:]
        cursor = end
    output.extend(master[cursor:offset])
    new_offset = len(output)
    output.extend(b"\n".join([header, subsection] + [r.rstrip() + b" " for r in refs]))
    output.extend(b"\ntrailer" + trailer.rsplit(b"startxref", 1)[0])
    output.extend(f"startxref\n{new_offset}\n%%EOF\n".encode())
    if sha256(output).hexdigest() != layout["published_sha256"]:
        raise ValueError("Revised PDF verification failed")
    return output


def revise(directory):
    layouts = json.loads(Path(__file__).with_name("form3_email_layouts.json").read_text(encoding="utf-8"))
    for filename, layout in layouts.items():
        target = directory / filename
        result = render(target.read_bytes(), layout)
        target.write_bytes(result)
        print(f"Verified updated Email 1 in {filename}", flush=True)
