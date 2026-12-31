import base64, threading, os, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

D = os.path.dirname(os.path.abspath(__file__))
class H(SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=D, **k)
    def log_message(s, *a): pass
srv = ThreadingHTTPServer(('127.0.0.1', 8766), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = 'http://127.0.0.1:8766/out7.html'
img = {}
def snap(p, k, el=None):
    b = (p.locator(el) if el else p).screenshot(type='jpeg', quality=72)
    open(os.path.join(D, f'm7_{k}.jpg'), 'wb').write(b); img[k] = base64.b64encode(b).decode()

with sync_playwright() as pw:
    br = pw.chromium.launch(channel='msedge')
    ctx = br.new_context(viewport={'width': 1600, 'height': 1000})
    p = ctx.new_page(); p.goto(U + '#ins'); p.wait_for_selector('.demo', timeout=60000); p.wait_for_selector('#b-idec .dec', timeout=60000); p.wait_for_timeout(1500)
    snap(p, 'ins')
    p.click('#t-dash'); p.wait_for_timeout(2500)
    snap(p, 'dash')
    p.locator('#find').fill('621131'); p.locator('#res button').first.click(); p.wait_for_timeout(2500); snap(p, 'outlet')
    p.click('[data-close]')
    for t in ['rev', 'uni', 'quiz', 'api']:
        p.click(f'#t-{t}'); p.wait_for_timeout(2000); snap(p, t)
    p.locator('.src details summary').click(); p.wait_for_timeout(300); snap(p, 'src', '[data-wg=asrc]')
    p.click('#t-dash'); p.click('#b-edit'); p.select_option('#c-k', 'chart'); p.select_option('#c-m', 'hs'); p.select_option('#c-g', 'reg'); p.wait_for_timeout(1500)
    snap(p, 'edit')
    br.close()
srv.shutdown()
t = open(os.path.join(D, 'manual7.html'), encoding='utf-8').read()
for k, v in img.items(): t = t.replace('{' + k + '}', v)
assert '{dash}' not in t and '{edit}' not in t and '{src}' not in t
open(sys.argv[1], 'w', encoding='utf-8').write(t); print('manual', len(t))
