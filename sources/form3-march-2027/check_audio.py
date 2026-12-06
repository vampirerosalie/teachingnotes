"""Verify local generated audio assets, repetition and alignment to the source."""
from pathlib import Path
import json
import hashlib
import importlib.util
import sys
import re

base = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("march_audio", base / "build_audio.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
import soundfile as sf
import numpy as np

checks = []
unique = {x["key"]: x for x in build.plan if x["kind"] == "speech"}
missing = []
for key, item in unique.items():
    path = build.CACHE / (key + ".wav")
    if not path.exists():
        missing.append(key)
        continue
    samples, sr = sf.read(path)
    seconds = len(samples) / sr
    peak = float(np.max(np.abs(samples)))
    rms = float(np.sqrt(np.mean(samples ** 2)))
    words = len(re.findall(r"\b[\w'-]+\b", item["text"]))
    checks.append({"key": key, "speaker": item["speaker"], "words": words,
                   "duration": round(seconds, 3), "wpm": round(words / seconds * 60, 1),
                   "peak": round(peak, 4), "rms": round(rms, 4)})
    assert sr == 24000 and samples.ndim == 1
    assert 0.01 < peak < 0.999 and rms > 0.001
    assert np.isfinite(samples).all()
summary = {"expected_unique_chunks": len(unique), "ready_chunks": len(checks),
           "missing_chunks": len(missing), "source_sha256": hashlib.sha256(build.source_bytes).hexdigest(),
           "by_speaker": {}}
for speaker in build.VOICES:
    rows = [x for x in checks if x["speaker"] == speaker]
    if rows:
        seconds = sum(x["duration"] for x in rows)
        summary["by_speaker"][speaker] = {"chunks": len(rows), "seconds": round(seconds, 2),
            "weighted_wpm": round(sum(x["words"] for x in rows) / seconds * 60, 1),
            "max_peak": max(x["peak"] for x in rows), "min_rms": min(x["rms"] for x in rows)}
if not missing:
    manifest = json.loads((base / "audio_chapters.json").read_text())
    assert manifest["checks"]["source_sha256"] == summary["source_sha256"]
    assert manifest["checks"]["audio_sha256"] == hashlib.sha256(build.OUTPUT.read_bytes()).hexdigest()
    for part in (2, 3, 4, 5):
        p1 = [x["key"] for x in build.plan if x.get("tag") == f"part{part}_pass1"]
        p2 = [x["key"] for x in build.plan if x.get("tag") == f"part{part}_pass2"]
        assert p1 and p1 == p2
    for question in range(1, 6):
        p1 = [x["key"] for x in build.plan if x.get("tag") == f"part1_q{question}_pass1"]
        p2 = [x["key"] for x in build.plan if x.get("tag") == f"part1_q{question}_pass2"]
        assert p1 and p1 == p2
    summary["repetition_alignment"] = "passed"
    summary["final_source_and_audio_hashes"] = "passed"
    summary["duration_minutes"] = manifest["checks"]["duration_minutes"]
    (base / "audio_quality_checks.json").write_text(json.dumps({"summary": summary, "chunks": checks}, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
