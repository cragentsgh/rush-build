import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,w,h,s in [('iphone',440,956,3),('ipad',1032,1376,2)]:
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=s,has_touch=True,is_mobile=True)
        pg=c.new_page();pg.goto('file:///home/ubuntu/workspaces/lct/rush-ios/App/index.html');pg.wait_for_timeout(1500)
        pg.screenshot(path=f'shots/{name}-1.png')
        for i in range(2,5):
            for _ in range(6):
                pg.touchscreen.tap(w//2,h//2);pg.wait_for_timeout(450)
            pg.wait_for_timeout(300);pg.screenshot(path=f'shots/{name}-{i}.png')
        c.close()
    b.close()
