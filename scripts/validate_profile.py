#!/usr/bin/env python3
"""Validate local profile assets and README references before publication."""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
SVG = ROOT / "assets" / "signal-console.svg"
GIF = ROOT / "assets" / "signal-console.gif"


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def validate() -> None:
    for path in (README, SVG, GIF):
        if not path.is_file():
            fail(f"missing {path.relative_to(ROOT)}")

    readme = README.read_text(encoding="utf-8")
    for relative in re.findall(r'(?:src|srcset)="(\./[^"]+)"', readme):
        target = (ROOT / relative).resolve()
        if ROOT not in target.parents or not target.is_file():
            fail(f"broken relative asset reference: {relative}")

    svg_text = SVG.read_text(encoding="utf-8")
    lowered = svg_text.lower()
    for banned in ("<script", "javascript:", "onload="):
        if banned in lowered:
            fail(f"unsafe or remote SVG content: {banned}")
    if re.search(r'(?:href|xlink:href)=["\']https?://', lowered) or "url(http" in lowered:
        fail("SVG contains a remote resource")
    root = ET.fromstring(svg_text)
    namespace = "{http://www.w3.org/2000/svg}"
    if root.find(f"{namespace}title") is None or root.find(f"{namespace}desc") is None:
        fail("SVG must contain title and desc")

    with Image.open(GIF) as image:
        size = image.size
        frame_count = getattr(image, "n_frames", 1)
    if size != (1200, 420):
        fail(f"unexpected GIF dimensions: {size}")
    if frame_count < 2:
        fail("GIF is not animated")

    public_repos = {
        "mizan",
        "nova-mcp",
        "outbound-intelligence-engine",
        "amirkazemkhani.com",
        "real-estate-odoo",
        "phantom-transition",
    }
    linked_repos = set(re.findall(r"https://github\.com/Kazemkhani/([A-Za-z0-9._-]+)", readme))
    unexpected = linked_repos - public_repos
    if unexpected:
        fail(f"unexpected repository links: {sorted(unexpected)}")

    if "http://" in readme:
        fail("README contains a non-TLS URL")

    print("PASS: README asset references resolve")
    print("PASS: SVG is valid XML, accessible, local-only, and script-free")
    print(f"PASS: GIF is 1200x420 with {frame_count} frames")
    print(f"PASS: repository links are limited to {len(linked_repos)} approved public repos")


if __name__ == "__main__":
    validate()
