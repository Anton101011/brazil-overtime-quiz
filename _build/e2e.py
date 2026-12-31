import json, threading, sys, os, re
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

D = os.path.dirname(os.path.abspath(__file__))
HITS = []

class H(SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=D, **k)
    def log_message(s, *a): pass
    def cors(s):
        s.send_header('Access-Control-Allow-Origin', '*')
        s.send_header('Access-Control-Allow-Headers', 'Authorization, Content-Type')
    def do_OPTIONS(s):
        s.send_response(204); s.cors(); s.end_headers()
    def do_GET(s):
        if not s.path.startswith('/api'): return super().do_GET()
        HITS.append((s.path, s.headers.get('Authorization')))
        if s.headers.get('Authorization') != 'Bearer T0K':
            s.send_response(401); s.cors(); s.end_headers(); return
        b = json.dumps({'rows': [{'matricula': 'E2E-1', 'nome': 'Teste', 'codigo': sys.argv[1], 'competencia': '2026-11',
                                  'salario': 2000, 'horas_extras': 90, 'valor_he': 100, 'idade': 30}]}).encode()
        s.send_response(200); s.cors(); s.send_header('Content-Type', 'application/json'); s.end_headers(); s.wfile.write(b)

srv = ThreadingHTTPServer(('127.0.0.1', 8765), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
U = 'http://127.0.0.1:8765/out7.html'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m) or (c or sys.exit(1))
lay = lambda p: json.loads(p.evaluate("localStorage.getItem('he-board-v5')"))['lay']

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='msedge')
    p = b.new_page(viewport={'width': 1600, 'height': 1500})
    errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(U); p.wait_for_selector('.demo', timeout=60000); p.wait_for_selector('#b-idec .dec', timeout=60000)
    ok(p.get_attribute('#t-ins', 'aria-selected') == 'true', 'decisions tab is the start page')
    ok(p.locator('#g-ins > .wg').count() == 7, 'decisions page has 7 widgets')
    n0 = p.locator('#b-idec .dec').count(); ok(n0 >= 3, f'decision cards shown ({n0})')
    ok('R$' in p.inner_text('#b-ibrief') and '演示' in p.inner_text('#b-ibrief'), 'briefing has amount and demo label')
    ok(p.locator('#b-ikpi .kt .spk').count() >= 5 and p.locator('#b-ikpi .dl').count() >= 5, 'KPI tiles have change and sparkline')
    ok(p.locator('#b-ifc svg path[stroke-dasharray]').count() == 1, 'forecast line drawn')
    ok(p.locator('#b-ihire tr[data-oi]').count() >= 1, 'hiring table has rows')
    p.fill('[data-par=bud]', '1'); p.press('[data-par=bud]', 'Enter'); p.locator('[data-par=bud]').blur()
    ok(p.locator('#b-idec .dec.l2', has_text='预算').count() == 1, 'budget setting raises forecast card to decide-now')
    p.fill('[data-par=bud]', '0'); p.locator('[data-par=bud]').blur()
    p.fill('[data-par=tgt]', '200'); p.locator('[data-par=tgt]').blur()
    ok(p.locator('#b-ihire tr[data-oi]').count() == 0, 'raising OT target empties hiring table')
    p.fill('[data-par=tgt]', '30'); p.locator('[data-par=tgt]').blur()
    p.click('#b-th'); ok(p.get_attribute('html', 'data-theme') == 'dark', 'dark theme on'); p.click('#b-th'); ok(p.get_attribute('html', 'data-theme') == 'light', 'light theme back')
    g = p.locator('#b-idec [data-gor]').first
    if g.count():
        reg = g.get_attribute('data-gor'); g.click(); ok(p.get_attribute('#t-dash', 'aria-selected') == 'true' and p.input_value('#f-reg') == reg, 'region card opens board filtered to ' + reg)
        p.select_option('#f-reg', 'all')
    p.click('#t-ins'); r = p.locator('#b-idec [data-rf]').first; r.click(); ok(p.get_attribute('#t-rev', 'aria-selected') == 'true', 'compliance card opens review')
    p.click('#t-dash'); p.wait_for_selector('#g-dash > .wg')
    p.select_option('#f-col', 'cpk'); p.wait_for_selector('[data-qk]')
    num = lambda: int(re.search(r'(\d+)', p.inner_text('#leg').split('导出')[0].split('显示')[-1]).group(1))
    n0 = num(); p.click('[data-qk="4"]'); n1 = num(); ok(n1 < n0 and 'off' in p.get_attribute('[data-qk="4"]', 'class'), f'legend filter hides top bucket {n0}->{n1}')
    with p.expect_download(timeout=60000) as dw: p.click('#b-mapx')
    f = dw.value; ok(f.suggested_filename.startswith('map_2026-11'), 'map export downloads ' + f.suggested_filename)
    p.click('[data-qk="4"]'); ok(num() == n0, 'legend filter restored'); p.select_option('#f-col', 'kind')
    p.click('#b-top [data-ts=hpp]'); v = [float(x.replace(' h', '').replace('.', '').replace(',', '.')) for x in p.locator('#b-top tbody tr td:nth-child(4)').all_inner_texts()]
    ok(v == sorted(v, reverse=True) and '由高到低' in p.inner_text('#h-top'), 'table sorted by OT hours high to low')
    p.click('#b-top [data-ts=hpp]'); v = [float(x.replace(' h', '').replace('.', '').replace(',', '.')) for x in p.locator('#b-top tbody tr td:nth-child(4)').all_inner_texts()]
    ok(v == sorted(v) and '由低到高' in p.inner_text('#h-top'), 'second click reverses to low to high')
    p.click('#b-top [data-ts=hs]')
    def num_(t):
        t = t.replace('R$', '').replace(' ', '').replace('%', '').replace('.', '').replace(',', '.')
        m = 1e6 if t.endswith('mi') else 1e3 if t.endswith('mil') else 1
        return float(t.replace('mil', '').replace('mi', '')) * m
    p.click('#b-ver thead th:nth-child(4)'); v = [num_(x) for x in p.locator('#b-ver tbody tr td:nth-child(4)').all_inner_texts()]
    ok(len(v) > 3 and v == sorted(v, reverse=True), 'generic sort: payroll items high to low')
    p.click('#b-ver thead th:nth-child(4)'); v = [num_(x) for x in p.locator('#b-ver tbody tr td:nth-child(4)').all_inner_texts()]
    ok(v == sorted(v), 'generic sort: second click low to high')
    tot_ = p.locator('#b-top tbody tr').count(); p.fill('[data-tf=top]', 'SP'); vis = p.locator('#b-top tbody tr:visible').count()
    ok(0 < vis < tot_, f'quick filter top table {tot_}->{vis}'); p.fill('[data-tf=top]', '')
    t0 = p.get_attribute('#b-mix rect.hit >> nth=10', 'data-tip').count('\n'); p.click('#b-mix [data-mx="0"]')
    t1 = p.get_attribute('#b-mix rect.hit >> nth=10', 'data-tip').count('\n'); ok(t1 == t0 - 1, 'mix legend hides a series'); p.click('#b-mix [data-mx="0"]')
    def dlw(id_, tab=None):
        if tab: p.click(f'#t-{tab}'); p.evaluate('scrollTo(0,0)'); p.wait_for_selector(f'[data-wx={id_}]'); p.wait_for_timeout(1500)
        try:
            with p.expect_download(timeout=20000) as dw: p.click(f'[data-wx={id_}]')
        except Exception as ex:
            print('DBG', id_, p.evaluate(f"(()=>{{const e=document.querySelector('[data-wx={id_}]'),r=e.getBoundingClientRect();return [r.x,r.y,r.width,document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.outerHTML.slice(0,80),getComputedStyle(e).display]}})()").__repr__().encode('ascii','replace')); p.screenshot(path='dbg.png'); print('ERRS', repr(errs).encode('ascii','replace')); print(repr(p.evaluate('wRows("upanel").length')))  ; raise
        return dw.value.suggested_filename
    for tab, ids in [('dash', ['kpi', 'side', 'trend', 'mix', 'out', 'top', 'ver']), ('ins', ['ibrief', 'ikpi', 'idec', 'ifc', 'iopp', 'ihire']), ('rev', ['rkpi', 'rsum', 'rhs', 'rht', 'rru', 'rbook']), ('uni', ['upanel', 'utable']), ('quiz', ['qprog', 'qmist']), ('api', ['arule', 'alog', 'afld'])]:
        names = [dlw(i, tab if j == 0 else None) for j, i in enumerate(ids)]
        ok(all(names), f'{tab}: every module exports ' + ', '.join(names))
    p.click('#t-rev'); n0 = p.locator('#b-rhs rect.hit').count(); p.click('#b-rhs [data-hg="1"]'); n1 = p.locator('#b-rhs rect.hit').count()
    ok(n1 < n0, f'review health legend filters regions {n0}->{n1}'); p.click('#b-rhs [data-hg="1"]')
    ok(p.locator('[data-wx=qcard]').count() == 0, 'quiz card has no export button')
    p.click('#t-dash'); p.wait_for_selector('#g-dash > .wg')
    ok(p.locator('#g-dash > .wg').count() == 8, 'dash has 8 widgets')
    p.click('#b-edit'); ok(p.is_visible('#ebar'), 'edit bar visible')
    # drag "trend" before "map"
    h = p.locator('[data-wg=trend] .hd').bounding_box(); m = p.locator('[data-wg=map]').bounding_box()
    p.mouse.move(h['x'] + 5, h['y'] + 5); p.mouse.down(); p.mouse.move(m['x'] + 20, m['y'] + 60, steps=8); p.mouse.up()
    order = [x['i'] for x in lay(p)['dash']]; ok(order.index('trend') < order.index('map'), 'drag reorder saved: ' + ','.join(order))
    # resize "mix" to wider/taller
    r = p.locator('[data-wg=mix] .rz').bounding_box(); w0 = next(x for x in lay(p)['dash'] if x['i'] == 'mix')
    p.mouse.move(r['x'] + 8, r['y'] + 8); p.mouse.down(); p.mouse.move(r['x'] + 300, r['y'] + 150, steps=8); p.mouse.up()
    w1 = next(x for x in lay(p)['dash'] if x['i'] == 'mix'); ok(w1['w'] > w0['w'] and w1['h'] > w0['h'], f"resize saved {w0} -> {w1}")
    # new chart widget: health by state
    p.select_option('#c-k', 'chart'); p.select_option('#c-m', 'hs'); p.select_option('#c-g', 'uf'); p.fill('#c-t', '各州健康度'); p.click('#c-add')
    cw = [x['i'] for x in lay(p)['dash'] if x['i'].startswith('c')]; ok(len(cw) == 1, 'custom chart added')
    ok(p.locator(f'[data-wg={cw[0]}] svg').count() == 1 and p.inner_text(f'#h-{cw[0]}') == '各州健康度', 'custom chart renders with title')
    # new KPI tile
    p.select_option('#c-k', 'kpi'); p.select_option('#c-m', 'cpk'); p.click('#c-add')
    ok(len([x for x in lay(p)['dash'] if x['i'].startswith('c')]) == 2, 'custom KPI tile added')
    # edit the chart: switch to table
    p.click(f'[data-cfg={cw[0]}]'); p.select_option('#c-c', 'tbl'); p.click('#c-add')
    ok(p.locator(f'[data-wg={cw[0]}] table').count() == 1, 'custom chart edited to table')
    # hide + add back
    p.click('[data-rm=ver]'); ok(p.locator('[data-wg=ver]').count() == 0 and p.locator('[data-add=ver]').count() == 1, 'hide ver, add-back offered')
    p.click('[data-add=ver]'); ok(p.locator('[data-wg=ver]').count() == 1, 'ver added back')
    p.screenshot(path=os.path.join(D, 'e2e_edit.png'), full_page=True)
    p.click('#e-done'); ok(not p.is_visible('#ebar'), 'leave edit mode')
    # persist across reload
    p.reload(); p.wait_for_selector('.demo', timeout=60000); p.click('#t-dash'); p.wait_for_selector('#g-dash > .wg')
    o2 = [x['i'] for x in lay(p)['dash']]; ok(o2 == [x['i'] for x in lay(p)['dash']] and p.locator(f'[data-wg={cw[0]}] table').count() == 1, 'layout persists after reload')
    p.screenshot(path=os.path.join(D, 'e2e_dash.png'), full_page=True)
    # other tabs editable too
    for t in ['rev', 'uni', 'quiz', 'api']:
        p.click(f'#t-{t}'); ok(p.locator(f'#g-{t} > .wg').count() >= 3, f'{t} widgets mounted')
    # data source: example present, point it at the mock API
    ok(p.locator('.src').count() == 1, 'example source shown')
    url = 'http://127.0.0.1:8765/api/overtime?month={month}'
    p.fill('[data-s="0"][data-k=url]', url); p.press('[data-s="0"][data-k=url]', 'Tab')
    p.locator('.src details summary').click()
    p.fill('[data-s="0"][data-k=hd]', 'Authorization: Bearer WRONG'); p.press('[data-s="0"][data-k=hd]', 'Tab')
    p.click('[data-test="0"]'); p.wait_for_function("document.body.innerText.includes('HTTP 401')", timeout=10000); ok(True, 'wrong token -> HTTP 401 shown')
    p.locator('.src details summary').click()
    p.fill('[data-s="0"][data-k=hd]', 'Authorization: Bearer T0K'); p.press('[data-s="0"][data-k=hd]', 'Tab')
    p.click('[data-test="0"]'); p.wait_for_function("document.body.innerText.includes('连接成功')", timeout=10000); ok(True, 'test connection ok')
    p.click('[data-run="0"]'); p.wait_for_function("document.body.innerText.includes('已载入 1 行')", timeout=10000); ok(True, 'fetch now ingests rows')
    ok(any('month=2026-' in h[0] for h in HITS), 'placeholder {month} filled: ' + HITS[-1][0])
    ok(p.locator('#b-alog tr').count() >= 4, 'log has entries')
    p.select_option('[data-s="0"][data-k=sc]', 'min'); ok(p.locator('[data-s="0"][data-k=n]').count() == 1, 'schedule every-N-minutes field shown')
    p.screenshot(path=os.path.join(D, 'e2e_api.png'), full_page=True)
    p.click('#t-dash'); p.fill('#find', 'E2E-1'); ok('E2E-1' in p.inner_text('#res'), 'fetched staff searchable on board'); ok('DEMO-' not in p.inner_text('#b-side') and p.locator('.demo').count()==0, 'demo data cleared once real data arrives')
    ok(not errs, 'no page errors ' + ';'.join(errs))
    b.close()
srv.shutdown(); print('E2E_OK')
