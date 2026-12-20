#!/usr/bin/env python3
"""Generate Becouse eye SVG and save to file."""

from pathlib import Path
import sys

# Read the previously generated sample SVG
svg_path = Path('tmp_patch/becouse_eyes_sample.svg')
if not svg_path.is_file():
    print("ERROR: becouse_eyes_sample.svg not found", file=sys.stderr)
    sys.exit(1)

inner = svg_path.read_text(encoding="utf-8")
# Wrap in proper SVG using string concatenation to avoid escape issues
head = '<svg xmlns="http://www.w3.org/2000/svg" width="60px" height="30px" viewBox="-40 -20 80 40">\n'
tail = "</svg>\n"
full_svg = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"no\"?>\n" + head + inner + tail

# Write to file
out = Path('tmp_patch/becouse_eye_svg.svg')
out.write_text(full_svg, encoding="utf-8", newline="\n")
print(f"Eye SVG written to {out}")
