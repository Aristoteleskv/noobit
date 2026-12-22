#!/usr/bin/env python3
import zlib
import re
import sys

p = open('Builds/ComicBuilder.swf', 'rb').read()
raw = zlib.decompress(p[8:]) if p[:3]==b'CWS' else p
text = raw.decode('latin-1', errors='ignore')

# Find No Pack occurrences with context
print("=== No Pack occurrences with context ===")
for m in re.finditer('No Pack', text, re.IGNORECASE):
    start = max(0, m.start()-100)
    end = min(len(text), m.end()+100)
    ctx = text[start:end]
    print(f"No Pack at {m.start()}:")
    print(ctx)
    print()

# Look for pack-related ActionScript
print("=== Looking for pack/LOCAL_PACK in ABC ===")
# Search for strings related to pack loading
for pattern in ['new Pack', 'Pack', 'local_pack', 'LOCAL_PACK', 'flashvars', 'flashVar']:
    positions = [m.start() for m in re.finditer(pattern, text, re.IGNORECASE)]
    if positions:
        print(f'{pattern}: {len(positions)} occurrences')
        # show first one
        pos = positions[0]
        start = max(0, pos-50)
        end = min(len(text), pos+100)
        print(f'  First at {pos}: ...{text[start:end]}...')
    else:
        print(f'{pattern}: not found')

# Check for the pack variable usage
print("\n=== Checking for pack variable ===")
# Look for 'pack' as a variable name
positions = [m.start() for m in re.finditer(r'\bpack\b', text, re.IGNORECASE)]
print(f'\\bpack\\b: {len(positions)} occurrences at {positions[:5]}')
