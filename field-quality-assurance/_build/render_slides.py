# -*- coding: utf-8 -*-
"""Render the web slide deck to PNG (1920 x 1080), one file per slide, skipping the scenario slides (they hold animations).
Usage: python _build/render_slides.py <training_folder> <lang> [first last]"""
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT, LANG = sys.argv[1], sys.argv[2]
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
SRC = pathlib.Path(ROOT, '06_Slides', 'canvassing_slides.html').resolve().as_uri()
OUT = os.path.abspath(os.path.join(ROOT, '06_Slides', 'png'))
os.makedirs(OUT, exist_ok=True)
SC_FIRST, SC_LAST, TOTAL = 21, 42, 47
nums = [n for n in range(1, TOTAL + 1) if not SC_FIRST <= n <= SC_LAST]
if len(sys.argv) > 4:
    nums = [n for n in nums if int(sys.argv[3]) <= n <= int(sys.argv[4])]
prof = tempfile.mkdtemp()
for n in nums:
    out = os.path.join(OUT, f'{LANG}_{n:02d}.png')
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={prof}', '--window-size=1280,720',
                    '--force-device-scale-factor=1.5', '--virtual-time-budget=3000', f'--screenshot={out}', f'{SRC}?shot=1&lang={LANG}#{n}'],
                   check=True, capture_output=True)
print('rendered', len(nums), 'slides to', OUT)
