#!/usr/bin/env python3
import zlib
import re
import sys

p = open('Builds/ComicBuilder.swf', 'rb').read()
raw = zlib.decompress(p[8:]) if p[:3]==b'CWS' else p
text = raw.decode('latin-1', errors='ignore')

# Check for the pack-related code
print("=== Checking pack-related code ===")
for pattern in ['LOCAL_PACK', 'btype=4', 'eJzj4mZk']:
    count = text.count(pattern)
    print(f'{pattern}: {count} occurrences')

# Check for series related code
print("\n=== Checking series code ===")
for pattern in ['series.length', 'series[', 'series =']:
    # Escape [ and ] for regex
    esc_pattern = pattern.replace('[', '\[').replace(']', '\]')
    positions = [m.start() for m in re.finditer(esc_pattern, text, re.IGNORECASE)]
    print(f'{pattern}: {len(positions)} occurrences at {positions[:3] if positions else []}')

# Check for No Pack message
print("\n=== Checking No Pack ===")
positions = [m.start() for m in re.finditer('No Pack', text, re.IGNORECASE)]
print(f'No Pack: {len(positions)} occurrences at {positions[:3] if positions else []}')

# Check for art references
print("\n=== Checking art: references ===")
positions = [m.start() for m in re.finditer('art:', text, re.IGNORECASE)]
print(f'art:: {len(positions)} occurrences at {positions[:5]}')

# Check allowDomain
print("\n=== Checking allowDomain ===")
found = False
for m in re.finditer(r'allowDomain', text):
    start = max(0, m.start()-60)
    end = min(len(text), m.end()+60)
    ctx = text[start:end]
    haszzzz = "zzzz" in ctx.lower()
    print(f'allowDomain context: has zzzz = {haszzzz}')
    found = True
    break  # just first one
if not found:
    print('allowDomain not found in SWF')
