"""Fetch user-shared teaching PDF and audio materials for GitHub Pages.

These Google Drive files have been shared by the owner as anyone-with-link readers.
Downloads are verified against expected file sizes so broken HTML/Drive
confirmation pages never get published as PDF or audio.
"""
from pathlib import Path
import os
import hashlib
import time

import gdown

ASSETS = (
    (
        "1rZEVlDRvq8nedmK8F-9K1n89VmOFHOxq",
        Path("dist/assets/materials/f3-bi-units5-6-march-2027.pdf"),
        42_073_057,
        b"%PDF-",
    ),
    (
        "10CdPrDy9g7K1hPLixZkAkps2j9rW4RZt",
        Path("dist/assets/materials/f3-bi-units5-6-march-2027-listening.mp3"),
        21_905_120,
        None,
    ),
    (
        "1ZeB3c6Nmb_lGjPr3N5yjY1xfOFB-TshU",
        Path("dist/assets/materials/f3-bi-units3-4-february-2027-listening.mp3"),
        8_578_700,
        None,
    ),
    (
        "1gq6eoYIDuKM3QpnUxm2bCageRGdLpNls",
        Path("dist/assets/materials/f3-bi-units3-4-february-2027.pdf"),
        17_579_394,
        b"%PDF-",
    ),
    (
        "1N10lvS3abuebqILCs6ufVS_61hQh16ym",
        Path("dist/assets/materials/f3-bi-units1-2-complete.pdf"),
        37_522_640,
        b"%PDF-",
    ),
    (
        "1sUAA4PnQCwH0MkWGamt6lPt_jp4I4wMU",
        Path("dist/assets/materials/f3-bi-units1-2-listening.mp3"),
        19_446_380,
        None,
    ),
    (
        "1m4wvtzLJEy0cCfDbEdkMsuQ9B8YUO4D8",
        Path("dist/assets/materials/f3-bi-september-2026-no-cover.pdf"),
        126_270,
        b"%PDF-",
    ),
    (
        "18cKJJsgJUFnoe0XPSVEKZfn4jhR5gZ7B",
        Path("dist/assets/materials/f2-bm-novel-2027.pdf"),
        55_446_969,
        b"%PDF-",
    ),
    (
        "11yaZRcf4ByWZkb0RhCAqlvbdpBbTKKEB",
        Path("dist/assets/materials/f1-science-december-2026-chapter8-light-optics.pdf"),
        19_783_398,
        b"%PDF-",
    ),
)

for drive_id, destination, expected_size, signature in ASSETS:
    destination.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, 4):
        try:
            print(f"Downloading {destination.name} (attempt {attempt})", flush=True)
            downloaded = gdown.download(id=drive_id, output=str(destination), quiet=True)
            if not downloaded or not destination.is_file():
                raise RuntimeError("The Drive download returned no file")
            actual = destination.stat().st_size
            # The Meniti Impian PDF is consistently served by Google Drive with
            # six additional trailing bytes compared with its files.get metadata.
            # Accept that exact provider discrepancy, never arbitrary truncation.
            known_pdf_trailer = (
                drive_id in {
                    "18cKJJsgJUFnoe0XPSVEKZfn4jhR5gZ7B",
                    "11yaZRcf4ByWZkb0RhCAqlvbdpBbTKKEB",
                }
                and actual == expected_size + 6
            )
            if actual != expected_size and not known_pdf_trailer:
                raise RuntimeError(f"Unexpected file size: {actual} vs {expected_size}")
            if signature and destination.open("rb").read(len(signature)) != signature:
                raise RuntimeError("PDF header mismatch")
            if signature == b"%PDF-" and b"%%EOF" not in destination.read_bytes()[-4096:]:
                raise RuntimeError("PDF ending marker not found")
            if drive_id == "1gq6eoYIDuKM3QpnUxm2bCageRGdLpNls":
                digest = hashlib.sha256(destination.read_bytes()).hexdigest()
                if digest != "9a11e05da5ecafe50f13f835f5e4c8c209203c9fd4ee8f193ed0731fd5dded2a":
                    raise RuntimeError("February PDF does not match the approved revision")
            if drive_id == "1ZeB3c6Nmb_lGjPr3N5yjY1xfOFB-TshU":
                digest = hashlib.sha256(destination.read_bytes()).hexdigest()
                if digest != "c2c3dfe1f4e4ccb92a3c6bc36873fdfd0d3848fd5251a9a6ca1a43fbe8548403":
                    raise RuntimeError("February audio does not match the selected Drive file")
            march_hashes = {
                "1rZEVlDRvq8nedmK8F-9K1n89VmOFHOxq": "ec7f9cb4db5543a16e8a661261a27b737387b7e1689bac4e151c8a620b3adbfa",
                "10CdPrDy9g7K1hPLixZkAkps2j9rW4RZt": "9f0953c0f245339798feeae619fc3b8aebaacac4a49f425cde2168ea80c31e61",
            }
            if drive_id in march_hashes:
                digest = hashlib.sha256(destination.read_bytes()).hexdigest()
                if digest != march_hashes[drive_id]:
                    raise RuntimeError("March material does not match the verified master")
            print(f"Verified {destination}: {actual:,} bytes", flush=True)
            break
        except Exception as exc:
            print(f"Download check failed: {exc}", flush=True)
            destination.unlink(missing_ok=True)
            if attempt == 3:
                raise
            time.sleep(attempt * 2)
