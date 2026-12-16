import re, json, time, http.client, gzip, os, sys
MSG=re.compile(r'data-post="alkhalil_1/(\d+)"')
def parse(html):
    out=[]
    parts=html.split('<div class="tgme_widget_message_wrap js-widget_message_wrap">')
    for p in parts[1:]:
        m=MSG.search(p)
        if not m: continue
        pid=int(m.group(1))
        mt=re.search(r'<div class="tgme_widget_message_text js-message_text"[^>]*>(.*?)</div>\s*<div class="tgme_widget_message_footer', p, re.S)
        text=mt.group(1) if mt else ''
        date=re.search(r'<time datetime="([^"]+)"', p)
        media=sorted(set(re.findall(r'tgme_widget_message_(photo|video|document|audio|voice|sticker|poll|location|gif|roundvideo)', p)))
        views=re.search(r'tgme_widget_message_views">([^<]+)<', p)
        out.append({'id':pid,'text':text,'date':date.group(1) if date else '','media':media,'views':views.group(1) if views else '','html':p})
    nxt=re.search(r'tme_messages_more[^>]*data-before="(\d+)"', html)
    return out, (int(nxt.group(1)) if nxt else None)

seen={}
if os.path.exists('posts.json'):
    for m in json.load(open('posts.json')): seen[m['id']]=m
conn=None
def get(before=None):
    global conn
    url='/s/alkhalil_1' + (f'?before={before}' if before else '')
    for a in range(5):
        try:
            if conn is None: conn=http.client.HTTPSConnection('t.me',timeout=25)
            conn.request('GET',url,headers={'User-Agent':'Mozilla/5.0','Accept-Encoding':'gzip'})
            r=conn.getresponse(); b=r.read()
            if r.status!=200: raise Exception('status %s'%r.status)
            if r.getheader('Content-Encoding')=='gzip': b=gzip.decompress(b)
            return b.decode('utf-8','replace')
        except Exception as e:
            try: conn.close()
            except: pass
            conn=None; time.sleep(1+a)
    return ''
before = min(seen) if seen else None
pages=0
t0=time.time()
while time.time()-t0 < float(sys.argv[1] if len(sys.argv)>1 else 110):
    html=get(before)
    pages+=1
    if not html: print('no html'); break
    msgs,nxt=parse(html)
    if not msgs: print('no msgs'); break
    for m in msgs: seen.setdefault(m['id'],m)
    json.dump([seen[k] for k in sorted(seen)], open('posts.json','w'), ensure_ascii=False)
    if not nxt or nxt<=1: print('done at',min(seen)); break
    before=nxt
print('RUN pages',pages,'total',len(seen),'min',min(seen),'max',max(seen))
