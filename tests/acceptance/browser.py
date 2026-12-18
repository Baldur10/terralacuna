"""Optional QA runner. Uses host Chromium and Playwright, writes ignored local captures."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
out=Path('shots')
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    p=b.new_page()
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(Path('apps/web/index.html').resolve().as_uri())
    assert p.locator('#workspace').is_visible(), errors
    for width,height in [(1440,900),(1280,800),(1024,768),(390,844),(320,720)]:
        p.set_viewport_size(dict(width=width,height=height))
        for variant in ['light','dark','opaque','reduced']:
            p.emulate_media(reduced_motion='reduce' if variant=='reduced' else 'no-preference')
            p.evaluate("v=>{theme(v==='dark');document.documentElement.toggleAttribute('data-solid',v==='opaque')}",variant)
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), (width,variant)
            p.screenshot(path=out/f'{width}-{variant}.png',full_page=True)
    p.click('#tabA')
    p.focus('#mapA')
    p.keyboard.press('ArrowRight')
    assert p.input_value('#col')=='11'
    p.select_option('#date','1')
    assert '2024-07-04' in p.inner_text('#evidence')
    p.click('#tools')
    p.click('#plus')
    p.click('#mask')
    assert 'hidden' in p.inner_text('#warning')
    for rule in ('check','effort','exposure'):
        p.select_option('#relation',rule)
        p.click('#detail')
        assert p.locator('tbody tr').count()==5
        p.keyboard.press('Escape')
    p.click('#export')
    for kind in ['json','csv']:
        with p.expect_download() as dl: p.click('#'+kind)
        s=dl.value.path().read_text()
        if kind=='json': assert json.loads(s)==p.evaluate('selected()')
        else: assert len(s.splitlines())==1585
    p.keyboard.press('Escape')
    p.click('#reset')
    p.set_viewport_size(dict(width=1280,height=800))
    p.pdf(path=out/'print.pdf',prefer_css_page_size=True)
    assert not errors, errors
    print('20 layouts, keyboard, time, zoom, mask, rules, JSON and CSV passed')
    b.close()
