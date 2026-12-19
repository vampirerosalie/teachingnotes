"""Fetch user-shared teaching PDF and audio materials for GitHub Pages.

These Google Drive files have been shared by the owner as anyone-with-link readers.
Downloads are verified against expected file sizes so broken HTML/Drive
confirmation pages never get published as PDF or audio.
"""
from pathlib import Path
import os
import hashlib
import time
import urllib.request

import gdown

ASSETS = (
    (
        "1PXxyDeX8vCgusPEDh1nXvESQ65l4wn8-",
        Path("dist/assets/materials/f3-bi-units1-12-september-2027.pdf"),
        18_860_010,
        b"%PDF-",
    ),
    (
        "1PH3GgrWBPmrBhzKtYQWhUSOAX3Ayp3Ki",
        Path("dist/assets/materials/f3-bi-unit11-july-2027.pdf"),
        23_807_561,
        b"%PDF-",
    ),
    (
        "1RicsROLp2bhcFnb8Ym1V8Eidff2kxDOO",
        Path("dist/assets/materials/f2-bm-komsas-december-2026.pdf"),
        23_923_608,
        b"%PDF-",
    ),
    (
        "1TaCtaeeqLpYa4lNUgEhzxU1VIM_NCnAk",
        Path("dist/assets/materials/f2-bm-komsas-set2-december-2026.pdf"),
        17_761_389,
        b"%PDF-",
    ),
    (
        "1woo7QNJru9Kl5iZHerKIa2DtFuU8dD6W",
        Path("dist/assets/materials/f3-bi-unit10-june-2027-r2.pdf"),
        26527867,
        b"%PDF-",
    ),
    (
        "18bILPuX63NGkoKDYrSaCz_cnZ_Sx1Obe",
        Path("dist/assets/materials/f3-bi-unit9-may-2027-r4.pdf"),
        37499806,
        b"%PDF-",
    ),
    (
        "12fosUg-ro7HXhqdtkMW00u0SjxBKdKH1",
        Path("dist/assets/materials/f3-bi-units7-8-april-2027-r4.pdf"),
        46_832_986,
        b"%PDF-",
    ),
    (
        "1rZEVlDRvq8nedmK8F-9K1n89VmOFHOxq",
        Path("dist/assets/materials/f3-bi-units5-6-march-2027-r3.pdf"),
        42064685,
        b"%PDF-",
    ),
    (
        "10CdPrDy9g7K1hPLixZkAkps2j9rW4RZt",
        Path("dist/assets/materials/f3-bi-units5-6-march-2027-listening.mp3"),
        15_514_999,
        None,
    ),
    (
        "1ZeB3c6Nmb_lGjPr3N5yjY1xfOFB-TshU",
        Path("dist/assets/materials/f3-bi-units3-4-february-2027-listening.mp3"),
        12_899_619,
        None,
    ),
    (
        "1gq6eoYIDuKM3QpnUxm2bCageRGdLpNls",
        Path("dist/assets/materials/f3-bi-units3-4-february-2027-tnr.pdf"),
        18_066_377,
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
            if drive_id == "1RicsROLp2bhcFnb8Ym1V8Eidff2kxDOO" and attempt == 2:
                # The Drive file can change ahead of a catalogue update. Reuse
                # the published copy only if it passes the same checks below.
                public_url = (
                    "https://vampirerosalie.github.io/teachingnotes/assets/materials/"
                    + destination.name
                )
                urllib.request.urlretrieve(public_url, destination)
                downloaded = str(destination)
            else:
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
                if digest != "6914c00e842a4faee55f799b235efde630841353168bd874b8da344d10f8c255":
                    raise RuntimeError("February PDF does not match the approved revision")
            verified_hashes = {
                "1PXxyDeX8vCgusPEDh1nXvESQ65l4wn8-": "5f03c48d0ef08c3de1105902f79cf9be55342d7105ad9512f61ed9b5bab1b8b9",
                "1PH3GgrWBPmrBhzKtYQWhUSOAX3Ayp3Ki": "aeef9e582a5f56da07bf396089a41624628d5dd77056b3e92b915e8d48365db6",
                "1RicsROLp2bhcFnb8Ym1V8Eidff2kxDOO": "a7ec17f490e8157f3fb31787e04a567412b921b47ac7e5edbef6983cfebd6dd1",
                "1TaCtaeeqLpYa4lNUgEhzxU1VIM_NCnAk": "a1f730b42b17442e54c667ab48a4bb8179c9df522bf0a6aa7ef9945e047027b9",
                "1woo7QNJru9Kl5iZHerKIa2DtFuU8dD6W": "ec8d1d59042f3992563f1175f66099612cfa7927275f85ccb1f47c323b12362d",
                "18bILPuX63NGkoKDYrSaCz_cnZ_Sx1Obe": "5a4a0f08782f68d1a409ba8a39d548a82cebe7d61d94eb8ff7ac4f330240b4df",
                "12fosUg-ro7HXhqdtkMW00u0SjxBKdKH1": "7ffc345565f4622c79db6f52d8c3bd3b9c4c89ca80d46f6465e72974678cbbb8",
                "1rZEVlDRvq8nedmK8F-9K1n89VmOFHOxq": "d1363f938018a8e307e30d476ea40c1b691d32fcc5a375cc820c0cc03a4c5b2a",
                "10CdPrDy9g7K1hPLixZkAkps2j9rW4RZt": "d889594c54db5efbbcbbb8286f5ad180171b1a77255840a79ea45ae13f55b3e0",
                "1ZeB3c6Nmb_lGjPr3N5yjY1xfOFB-TshU": "e074d8f01af9f59e043063a955f8b4e337e96d59926b60e162304eb7ee092e90",
            }
            if drive_id in verified_hashes:
                digest = hashlib.sha256(destination.read_bytes()).hexdigest()
                if digest != verified_hashes[drive_id]:
                    raise RuntimeError("Material does not match the verified master")
            print(f"Verified {destination}: {actual:,} bytes", flush=True)
            break
        except Exception as exc:
            print(f"Download check failed: {exc}", flush=True)
            destination.unlink(missing_ok=True)
            if attempt == 3:
                raise
            time.sleep(attempt * 2)


# Generate only the five revised English Email 1 sections for the Library.
if __name__ == "__main__":
    from form3_emails import revise

    revise(Path("dist/assets/materials"))
