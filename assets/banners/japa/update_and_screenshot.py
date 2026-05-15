#!/usr/bin/env python3
"""
Update JAPA banners: embed logo as base64, swap colors to JAPA blue, export PNGs.
"""
import base64, os, time
from playwright.sync_api import sync_playwright

BASE   = '/home/user/UI-UX/assets/banners/japa'
CHROME = '/opt/pw-browsers/chromium-1194/chrome-linux/chrome'

# ── 1. Read & encode logo ────────────────────────────────────────────────────
with open(f'{BASE}/japa-logo.svg', 'rb') as f:
    logo_b64 = base64.b64encode(f.read()).decode()
LOGO_URL = f'data:image/svg+xml;base64,{logo_b64}'

# ── 2. Color substitutions (orange/coral → JAPA blue) ───────────────────────
REPLACEMENTS = [
    # Hex colors
    ('#FF8C42', '#52C2F2'),
    ('#FF6B35', '#3AABEC'),
    ('#FFB347', '#5CC5F5'),
    # rgba with spaces
    ('rgba(255, 107, 53, 0.5)',  'rgba(58, 171, 236, 0.5)'),
    ('rgba(255, 107, 53, 0.45)', 'rgba(58, 171, 236, 0.45)'),
    ('rgba(255, 107, 53, 0.4)',  'rgba(58, 171, 236, 0.4)'),
    ('rgba(255, 107, 53, 0.3)',  'rgba(58, 171, 236, 0.3)'),
    ('rgba(255, 107, 53, 0.25)', 'rgba(58, 171, 236, 0.25)'),
    ('rgba(255, 107, 53, 0.2)',  'rgba(58, 171, 236, 0.2)'),
    ('rgba(255, 107, 53, 0.15)', 'rgba(58, 171, 236, 0.15)'),
    # rgba no spaces
    ('rgba(255,107,53,0.5)',  'rgba(58,171,236,0.5)'),
    ('rgba(255,107,53,0.45)', 'rgba(58,171,236,0.45)'),
    ('rgba(255,107,53,0.4)',  'rgba(58,171,236,0.4)'),
    ('rgba(255,107,53,0.3)',  'rgba(58,171,236,0.3)'),
    ('rgba(255,107,53,0.25)', 'rgba(58,171,236,0.25)'),
    ('rgba(255,107,53,0.2)',  'rgba(58,171,236,0.2)'),
    ('rgba(255,107,53,0.15)', 'rgba(58,171,236,0.15)'),
    # amber rgba
    ('rgba(255, 179, 71, 0.2)', 'rgba(92, 197, 245, 0.2)'),
    ('rgba(255,179,71,0.2)',    'rgba(92,197,245,0.2)'),
    # Logo relative src → embedded data URL
    ('src="japa-logo.svg"', f'src="{LOGO_URL}"'),
]

BANNERS = [
    ('instagram-post-1080x1080.html',  1080, 1080),
    ('instagram-story-1080x1920.html', 1080, 1920),
    ('facebook-cover-820x312.html',     820,  312),
    ('twitter-header-1500x500.html',   1500,  500),
]

# ── 3. Apply updates to HTML files ───────────────────────────────────────────
for fname, *_ in BANNERS:
    path = f'{BASE}/{fname}'
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()
    for old, new in REPLACEMENTS:
        html = html.replace(old, new)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'  updated  {fname}')

# ── 4. Screenshot to PNG ─────────────────────────────────────────────────────
PNG_DIR = f'{BASE}/png'
os.makedirs(PNG_DIR, exist_ok=True)

print('\nLaunching Chromium…')
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=CHROME,
        args=['--no-sandbox', '--disable-dev-shm-usage']
    )
    for fname, w, h in BANNERS:
        page = browser.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
        page.goto(f'file://{BASE}/{fname}')
        # Wait for fonts / animations to settle
        try:
            page.wait_for_load_state('networkidle', timeout=6000)
        except Exception:
            pass
        time.sleep(1)
        out = f'{PNG_DIR}/{fname.replace(".html", ".png")}'
        page.screenshot(
            path=out,
            clip={'x': 0, 'y': 0, 'width': w, 'height': h},
            scale='device'
        )
        size_kb = os.path.getsize(out) // 1024
        print(f'  ✓  {fname.replace(".html",".png")}  ({w}×{h})  {size_kb} KB')
        page.close()
    browser.close()

print('\nDone — PNGs saved to', PNG_DIR)
