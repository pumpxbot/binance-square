from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(str(Path(__file__).parent/'x_profile'), headless=False)
    page = context.pages[0] if context.pages else context.new_page()
    page.goto('https://x.com/home')
    input('Sign in manually in the opened browser. Press Enter here when finished...')
    context.close()
