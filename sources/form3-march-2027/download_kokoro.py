"""Download public model assets only. Never reads or sends listening content."""
from pathlib import Path
from urllib.request import urlopen, Request
import hashlib
import json
import time

base = Path(__file__).resolve().parent / "kokoro_models"
base.mkdir(exist_ok=True)
release = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
assets = []
for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
    target = base / name
    url = release + name
    if not target.is_file():
        partial = target.with_suffix(target.suffix + ".partial")
        print("Downloading " + name, flush=True)
        count = 0
        report = time.monotonic()
        with urlopen(Request(url, headers={"User-Agent": "Kokoro-local-audio-setup"}), timeout=60) as response, partial.open("wb") as output:
            while block := response.read(1024 * 1024):
                output.write(block)
                count += len(block)
                if time.monotonic() - report > 10:
                    print(f"{name}: {count / 1048576:.1f} MB", flush=True)
                    report = time.monotonic()
        partial.replace(target)
    assets.append({"name": name, "url": url, "bytes": target.stat().st_size,
                   "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
    print(f"Ready: {name}, {target.stat().st_size} bytes", flush=True)
(base / "model_provenance.json").write_text(json.dumps(assets, indent=2), encoding="utf-8")
