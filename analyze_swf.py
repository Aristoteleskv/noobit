#!/usr/bin/env python3
import zlib
import sys
import re

p = open('Builds/ComicBuilder.swf', 'rb').read()
raw = zlib.decompress(p[8:]) if p[:3] == b'CWS' else p
text = raw.decode('latin-1', errors='ignore')

# Count various important items
patterns = {
    'BitStrips_font': text.count('BitStrips_font'),
    'BitStrips_fontb': text.count('BitStrips_fontb'),
    'BitStrips_fontvb': text.count('BitStrips_fontvb'),
    'BitStrips_fonti': text.count('BitStrips_fonti'),
    'BitStrips_fontbi': text.count('BitStrips_fontbi'),
    'series': text.count('series'),
    'drawMe': text.count('drawMe'),
    'setData': text.count('setData'),
    'No Pack': text.count('No Pack'),
    'art:': text.count('art:'),
    'new ComicSeries': text.count('new ComicSeries'),
    'ComicBuilder': text.count('ComicBuilder'),
}

for k, v in patterns.items():
    print(f"{k}: {v}")

# Check for key init functions
for func in ['function ComicBuilder', 'function ComicAuthor', 'function setData', 'function drawMe']:
    if func in text:
        pos = text.index(func)
        print(f"\n{func} found at position {pos}")
        start = max(0, pos-50)
        end = min(len(text), pos+100)
        print(f"  Context: ...{text[start:end]}...")
