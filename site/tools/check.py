"""Check the built site: broken links and anchors, missing images and assets, unlabelled fields, empty links and buttons,
heading skips, duplicate ids, orphan pages. Prints each problem; exit code 1 when there is any (build.py runs it last).

    python3 -I tools/check.py dist
"""
import re,glob,os,sys,collections,html
from html.parser import HTMLParser
out=sys.argv[1]; os.chdir(out)
pages=sorted(glob.glob('**/*.html',recursive=True))
issues=collections.defaultdict(list); inbound=collections.Counter()
class P(HTMLParser):
    def __init__(s): super().__init__(); s.ids=collections.Counter(); s.heads=[]; s.imgs=[]; s.a=[]; s.btn_noname=0; s.inputs=[]; s.labels=set(); s.cur_a=None; s.landmarks=set(); s.in_label=0
    def handle_starttag(s,t,a):
        a=dict(a)
        if 'id' in a: s.ids[a['id']]+=1
        if re.fullmatch(r'h[1-6]',t): s.heads.append(int(t[1]))
        if t=='img': s.imgs.append(a)
        if t=='a': s.a.append(a)
        if t in('main','nav','header','footer'): s.landmarks.add(t)
        if t=='label' and 'for' in a: s.labels.add(a['for'])
        if t=='label': s.in_label+=1
        if t in('input','select','textarea') and s.in_label: a['_wrapped']=1  # a field inside its <label> is labelled
        if t in('input','select','textarea') and a.get('type') not in('hidden','submit'): s.inputs.append(a)
    def handle_endtag(s,t):
        if t=='label': s.in_label=max(0,s.in_label-1)
for p in pages:
    t=open(p,encoding='utf-8').read(); x=P(); x.feed(t)
    for k,v in x.ids.items():
        if v>1: issues['dup id'].append(f'{p}#{k}x{v}')
    prev=0
    for h in x.heads:
        if h>prev+1 and prev: issues['heading skip'].append(f'{p}: h{prev}->h{h}'); break
        prev=h
    for a in x.a:
        h=a.get('href')
        if h is None: issues['a no href'].append(p); continue
        if h.startswith(('http:',)): issues['http link'].append(f'{p}: {h}')
        if h.startswith(('mailto:','tel:','http','#','javascript')):
            if h.startswith('#') and len(h)>1 and h[1:] not in x.ids: issues['bad anchor'].append(f'{p}: {h}')
            continue
        path=h.split('#')[0].split('?')[0]
        if not path: continue
        tgt=os.path.normpath(os.path.join(os.path.dirname(p),path)) if not path.startswith('/') else path.lstrip('/')
        if not os.path.exists(tgt): issues['broken link'].append(f'{p}: {h}')
        elif tgt.endswith('.html'):
            inbound[tgt]+=1
            frag=h.split('#')[1] if '#' in h else ''
            if frag and f'id="{frag}"' not in open(tgt,encoding='utf-8').read(): issues['bad anchor'].append(f'{p}: {h}')
        if a.get('target')=='_blank' and 'noopener' not in a.get('rel',''): issues['blank no noopener'].append(f'{p}: {h}')
    for i in x.imgs:
        if 'alt' not in i: issues['img no alt'].append(f'{p}: {i.get("src")}')
        s=i.get('src','')
        if s and not s.startswith(('http','data:')):
            tg=os.path.normpath(os.path.join(os.path.dirname(p),s))
            if not os.path.exists(tg): issues['missing img'].append(f'{p}: {s}')
    for i in x.inputs:
        if i.get('id') not in x.labels and not i.get('_wrapped') and not i.get('aria-label') and not i.get('aria-labelledby'): issues['unlabelled input'].append(f'{p}: {i.get("name")}')
    for lm in ('main',):
        if lm not in x.landmarks: issues['no main'].append(p)
    # links without accessible text
    for m in re.finditer(r'<a\b[^>]*>(.*?)</a>',t,re.S):
        inner=m.group(0)
        txt=re.sub(r'<[^>]+>','',m.group(1)).strip()
        if not txt and 'aria-label' not in inner and not re.search(r'alt="[^"]+"',inner): issues['empty link'].append(f'{p}: {inner[:80]}')
    for m in re.finditer(r'<button\b[^>]*>(.*?)</button>',t,re.S):
        inner=m.group(0); txt=re.sub(r'<[^>]+>','',m.group(1)).strip()
        if not txt and 'aria-label' not in inner: issues['empty button'].append(f'{p}: {inner[:80]}')
    for m in re.finditer(r'src="([^"]+\.(?:js|css))"|href="([^"]+\.css)"',t):
        s=m.group(1) or m.group(2)
        if s.startswith('http'): continue
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p),s))): issues['missing asset'].append(f'{p}: {s}')
for p in pages:
    if p not in inbound and p not in('index.html','404.html','vaata.html'): issues['orphan'].append(p)
# duplicate body content
bodies=collections.defaultdict(list)
for p in pages:
    t=open(p,encoding='utf-8').read(); m=re.search(r'<main.*?</main>',t,re.S)
    if m: bodies[hash(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',m.group(0))))].append(p)
for v in bodies.values():
    if len(v)>1: issues['duplicate main'].append(v)
for k,v in issues.items():
    print(f'== {k} ({len(v)})'); [print('  ',i) for i in v[:12]]
print('pages',len(pages))
sys.exit(1 if issues else 0)
