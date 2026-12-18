# Live race test. Default: the real wss://rush-api.algofunds.in/live. With --mock: a Python mock of the /live WebSocket contract (playwright route_web_socket)
# relays between 3 browser pages in one quick-match room. Checks every page sees the others and screenshots one.
import json, sys, time, urllib.parse
MOCK = '--mock' in sys.argv
from playwright.sync_api import sync_playwright
socks = []          # (ws, id, info)
started = [False]
def handler(ws):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(ws.url).query)
    me = {'id': 'p%d' % len(socks), 'name': q['name'][0], 'avatar': int(q['avatar'][0])}
    others = [s[2] for s in socks]
    socks.append((ws, me['id'], me))
    ws.send(json.dumps({'t': 'hello', 'you': me['id'], 'room': 'Q1', 'players': others + [me]}))
    for s in socks[:-1]: s[0].send(json.dumps({'t': 'join', 'p': me}))
    def on(msg):
        m = json.loads(msg); m['id'] = me['id']
        for s in socks:
            if s[1] != me['id']: s[0].send(json.dumps(m))
    ws.on_message(on)
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 390, 'height': 844})
    if MOCK: ctx.route_web_socket('wss://rush-api.algofunds.in/live**', handler)
    pages = []
    for i in range(3):
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file:///home/ubuntu/workspaces/lct/rush-ios/App/index.html'); pg.wait_for_timeout(400)
        if pg.is_visible('#nameIn'): pg.fill('#nameIn', 'Racer %d' % i); pg.click('#setSave')
        pg.click('#bCh'); pg.wait_for_timeout(200); pg.click('#chQuick'); pg.wait_for_timeout(300)
        pages.append(pg)
    pages[0].wait_for_timeout(500)
    at = int(time.time() * 1000) + 1500
    if MOCK:
        for s in socks: s[0].send(json.dumps({'t': 'start', 'seed': 7012, 'at': at}))
    pages[0].wait_for_timeout(4500)
    # page 0 taps a few times then rests on the floor; page 1 hops gently below the first obstacle
    for k in range(14):
        if k < 2: pages[0].keyboard.press('Space')
        if k % 3 == 0: pages[1].keyboard.press('Space')
        pages[0].wait_for_timeout(230)
    pages[0].screenshot(path='/tmp/claude-1001/live0.png'); pages[1].screenshot(path='/tmp/claude-1001/live1.png')
    print("page0 peers", pages[0].evaluate("JSON.stringify([...window.__peers.values()])"))
    for i, pg in enumerate(pages):
        print(i, pg.evaluate("JSON.stringify({mode:document.getElementById('sMode').textContent, opp:document.getElementById('opp').textContent, vs:document.getElementById('vsMsg').textContent})"))
    print('sockets', len(socks), 'errors', errs)
    b.close()
