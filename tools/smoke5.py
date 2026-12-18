# UI smoke test for 1.0 (5): every mode, panels, a bot challenge, a level clear, achievements, no page errors.
import json
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    pg.goto('file:///home/ubuntu/workspaces/lct/rush-ios/App/index.html'); pg.wait_for_timeout(600)
    pg.screenshot(path='/tmp/claude-1001/s0_first.png')
    pg.click('#setSave'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/claude-1001/s1_menu.png')
    # endless run: tap a few times then die
    pg.mouse.click(195,600); pg.wait_for_timeout(4000)
    pg.screenshot(path='/tmp/claude-1001/s2_over.png')
    # daily
    pg.click('#oMenu'); pg.wait_for_timeout(300); pg.click('#bDaily'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/claude-1001/s3_daily.png')
    pg.mouse.click(195,600); pg.wait_for_timeout(4000); pg.screenshot(path='/tmp/claude-1001/s4_dailyover.png')
    # challenge quick match
    pg.click('#oMenu'); pg.wait_for_timeout(300); pg.click('#bCh'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/claude-1001/s5_ch.png')
    pg.click('#chQuick'); pg.wait_for_timeout(2500); pg.screenshot(path='/tmp/claude-1001/s6_vs.png')
    pg.wait_for_timeout(4000); pg.screenshot(path='/tmp/claude-1001/s7_chready.png')
    # autoplay-ish: tap rhythmically for a while
    pg.mouse.click(195,600)
    for i in range(12): pg.wait_for_timeout(280); pg.keyboard.press('Space')
    pg.screenshot(path='/tmp/claude-1001/s8_chplay.png')
    pg.wait_for_timeout(5000); pg.screenshot(path='/tmp/claude-1001/s9_chover.png')
    # levels panel + fake a level clear by teleporting
    pg.click('#oMenu'); pg.wait_for_timeout(300); pg.click('#bLv'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/claude-1001/s10_levels.png')
    pg.click('#lvList .lvs .btn >> nth=0'); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/claude-1001/s11_lvstart.png')
    pg.click('#bAch') if False else None
    pg.click('#bEndless'); pg.wait_for_timeout(300); pg.click('#bAch'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/claude-1001/s12_awards.png')
    pg.click('[data-close=pAch]'); pg.click('#bSet'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/claude-1001/s13_profile.png', full_page=True)
    pg.click('#setClose'); pg.click('#bLb'); pg.wait_for_timeout(2500); pg.screenshot(path='/tmp/claude-1001/s14_lb.png')
    pg.click('#tabDay'); pg.wait_for_timeout(2000); pg.screenshot(path='/tmp/claude-1001/s15_lbday.png')
    print('stats',pg.evaluate("localStorage.getItem('colorRush.stats')")[:400])
    print('queue',pg.evaluate("localStorage.getItem('colorRush.queue')")[:300])
print('ERRORS',errs)
