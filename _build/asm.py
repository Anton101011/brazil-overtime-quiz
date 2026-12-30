import sys,io
p=io.open(sys.argv[2] if len(sys.argv)>2 else 'page2.html',encoding='utf-8').read()
d=io.open('data2.json',encoding='utf-8').read().replace('<','\\u003c')
js=io.open('lib/leaflet.js',encoding='utf-8').read();css=io.open('lib/leaflet.css',encoding='utf-8').read()
assert '</script' not in js.lower()
p=p.replace('/*DATA*/',d,1).replace('/*LEAFLET_JS*/',js,1).replace('/*LEAFLET_CSS*/',css,1)
io.open(sys.argv[1],'w',encoding='utf-8').write(p);print(len(p.encode()))
