# -*- coding: utf-8 -*-
import json,re,html,os,shutil,datetime,collections
from taxo import SECTIONS,TOPICS
SITE='/tmp/site'
SRC='/tmp/bayan'
NAME='فهرس قناة د. أحمد الخليل'
SUB='موسوعة للقراءة والبحث'
CH='https://t.me/alkhalil_1'
posts=json.load(open('classified.json'))
posts.sort(key=lambda p:p['id'])
NAMEOF={tid:n for tid,sid,n,t,k in TOPICS}
SIDOF={tid:sid for tid,sid,n,t,k in TOPICS}
SECNAME={sid:n for sid,n,d in SECTIONS}
SECDESC={sid:d for sid,n,d in SECTIONS}
# order posts: by topic then id
by_topic=collections.defaultdict(list)
for p in posts: by_topic[p['tid']].append(p)
for k in by_topic: by_topic[k].sort(key=lambda p:p['id'])
order=[]
for tid,sid,name,tags,kws in TOPICS:
    for p in by_topic.get(tid,[]): order.append(p)
# title
def title_of(p):
    lines=[l.strip() for l in p['text'].split('\n') if l.strip()]
    if not lines: return 'منشور'
    t=lines[0]
    if len(t)<18 and len(lines)>1: t=t+' '+lines[1]
    t=re.sub(r'\s+',' ',t).strip()
    return t[:120]
def snip_of(p):
    t=re.sub(r'\s+',' ',p['text']).strip()
    return t[:170]
for p in posts:
    p['title']=title_of(p); p['snip']=snip_of(p)
AR_DIGITS=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
def ar(n): return str(n).translate(AR_DIGITS)
def esc(s): return html.escape(s,quote=True)
def body_html(p):
    txt=p['html']
    # protect links, split lines
    lines=txt.split('\n')
    out=[]
    for i,line in enumerate(lines):
        l=line.strip()
        if not l: continue
        # verse highlight
        l=re.sub(r'(﴿[^﴾]{0,600}﴾)',lambda m:'<span class="ayah">%s</span>'%m.group(1),l)
        plain=re.sub(r'<[^>]+>','',l)
        if len(lines)>1 and len(plain)<=70 and (plain.endswith(':') or plain.endswith('؟')) and not plain.startswith('<'):
            out.append('<h3 data-b="%d">%s</h3>'%(i,l))
        else:
            out.append('<p data-b="%d">%s</p>'%(i,l))
    return '\n'.join(out)
def fmt_date(iso):
    try:
        d=datetime.datetime.fromisoformat(iso.replace('Z','+00:00'))
    except Exception:
        return ''
    months=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
    return '%s %s %s'%(ar(d.day),months[d.month-1],ar(d.year))

HEADER='''<header class="site"><div class="wrap bar">
  <a class="brand" href="{b}index.html"><svg class="logo" viewBox="0 0 64 64" width="64" height="64" aria-hidden="true">
<rect width="64" height="64" rx="14" fill="#0f5c4d"/>
<path d="M12 18c6-3 12-3 18 1v28c-6-4-12-4-18-1V18z" fill="#f6f2e8"/>
<path d="M52 18c-6-3-12-3-18 1v28c6-4 12-4 18-1V18z" fill="#fdfaf2"/>
<path d="M32 19v28" stroke="#b08326" stroke-width="2.4"/>
<path d="M17 26h10M17 32h10M37 26h10M37 32h10" stroke="#0f5c4d" stroke-width="1.6" opacity=".55" stroke-linecap="round"/>
</svg><span>{name}<small>{sub}</small></span></a>
  <div class="spacer"></div>
  <form class="searchbox" style="max-width:260px;margin:0" role="search" onsubmit="event.preventDefault();location.href='{b}search.html?q='+encodeURIComponent(this.q.value)">
    <input id="hq" name="q" type="search" placeholder="ابحث في الموسوعة…" aria-label="بحث" style="height:40px;font-size:15px">
  </form>
  <a class="iconbtn only-mobile" href="{b}search.html" title="بحث"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg></a>
  <a class="iconbtn" href="{b}favorites.html" title="المفضلة"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s-7-4.6-9.2-8.2C1 9.4 2.6 6 6 6c2 0 3.2 1.1 4 2.3.8-1.2 2-2.3 4-2.3 3.4 0 5 3.4 3.2 6.8C19 16.4 12 21 12 21z"/></svg><span class="txt">المفضلة</span></a>
  <button class="iconbtn" id="btnSettings" title="الإعدادات" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-2.9 1.2V21a2 2 0 1 1-4 0v-.1A1.7 1.7 0 0 0 7 19.4a1.7 1.7 0 0 0-1.9.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1A1.7 1.7 0 0 0 2.6 14H2.5a2 2 0 1 1 0-4h.1A1.7 1.7 0 0 0 4.6 7a1.7 1.7 0 0 0-.3-1.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1A1.7 1.7 0 0 0 10 2.6V2.5a2 2 0 1 1 4 0v.1A1.7 1.7 0 0 0 17 4.6a1.7 1.7 0 0 0 1.9-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1A1.7 1.7 0 0 0 21.4 10h.1a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.2 1z"/></svg></button>
  <button class="iconbtn" id="btnTheme" title="الوضع المظلم" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.8A8.5 8.5 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
</div></header>'''
MODALS='''<div class="modal" id="settingsModal" role="dialog" aria-modal="true" aria-label="الإعدادات">
  <div class="sheet">
    <button class="close" type="button" id="closeSettings" aria-label="إغلاق">×</button>
    <h2>الإعدادات</h2>
    <p class="sub">كل الاختيارات تُحفظ على جهازك.</p>
    <div class="row"><span>الوضع المظلم</span><button class="iconbtn" type="button" onclick="toggleTheme()">تبديل</button></div>
    <div class="row"><span>حجم الخط</span><span><button class="iconbtn" type="button" onclick="stepFont(-1)">أ−</button> <button class="iconbtn" type="button" onclick="stepFont(1)">أ+</button></span></div>
    <h2 style="margin-top:16px;font-size:17px">نوع الخط</h2>
    <p class="sub">ثلاثة وعشرون خطًا عربيًا مجانيًا (OFL) — الخط المختار وحده هو الذي يُحمَّل.</p>
    <div class="fontlist" id="fontlist"></div>
    <div class="row"><span>تحميل الموقع للقراءة بدون إنترنت</span><button class="iconbtn" type="button" id="btnOffline">تحميل</button></div>
    <div class="sub" id="offlineStatus" style="margin:6px 0 0"></div>
    <div class="row"><span>تثبيت التطبيق على الهاتف</span><button class="iconbtn" type="button" id="btnInstall" style="display:none">تثبيت</button></div>
  </div>
</div>
<div class="modal" id="fontModal" role="dialog" aria-modal="true" aria-label="نوع الخط">
  <div class="sheet">
    <button class="close" type="button" id="closeFontModal" aria-label="إغلاق">×</button>
    <h2>نوع الخط</h2>
    <p class="sub">اختر خطًا — يُطبَّق على كل الصفحات ويُحفظ على جهازك.</p>
    <div class="fontlist" id="fontlist2"></div>
  </div>
</div>
<div class="toast" role="status" aria-live="polite"></div>'''
def page(b,title,desc,body,extra='',bodyattr=''):
    return '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0f5c4d">
<link rel="manifest" href="{b}manifest.webmanifest">
<link rel="apple-touch-icon" href="{b}icons/icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400;600;700&family=Noto+Naskh+Arabic:wght@400;600;700&family=Amiri:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{b}assets/fonts.css?v=v1">
<link rel="stylesheet" href="{b}assets/style.css?v=v1">
<script>window.SITE_BASE="{b}";</script>
{extra}
</head>
<body{bodyattr}>{hdr}
{body}
<footer class="site"><div class="wrap">
  <p>{name} — {sub}. المصدر: <a href="{ch}" rel="noopener">قناة د. أحمد الخليل على تيليجرام</a></p>
  <p style="font-size:12px;opacity:.8">كل منشور منقول كما هو من القناة، ولكل منشور رابطه الأصلي في صفحته.</p>
</div></footer>
{modals}<script src="{b}assets/app.js?v=v1" defer></script>
</body></html>'''.format(b=b,title=esc(title),desc=esc(desc),hdr=HEADER.format(b=b,name=NAME,sub=SUB),body=body,extra=extra,bodyattr=bodyattr,modals=MODALS,name=NAME,sub=SUB,ch=CH)

RAW={p['id']:p for p in json.load(open('posts.json'))}
def media_info(p):
    h=RAW[p['id']]['html']
    out={'photos':[],'video':None,'doc':None}
    for m in re.finditer(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)",h):
        out['photos'].append(m.group(1))
    v=re.search(r'tgme_widget_message_video_player.*?background-image:url\(\'([^\']+)\'\)',h,re.S)
    if v: out['video']={'thumb':v.group(1)}
    d=re.search(r'tgme_widget_message_document_title[^>]*>(.*?)</div>\s*<div class="tgme_widget_message_document_extra"[^>]*>(.*?)</div>',h,re.S)
    if d: out['doc']={'name':html.unescape(re.sub('<[^>]+>','',d.group(1))),'size':html.unescape(re.sub('<[^>]+>','',d.group(2)))}
    return out
def media_block(p):
    mi=media_info(p); parts=[]
    if mi['photos']:
        imgs=''.join('<a class="ph" href="{0}" target="_blank" rel="noopener"><img src="{1}" alt="صورة مرفقة بالمنشور" loading="lazy" decoding="async"></a>'.format(esc(u),esc('../media/%d_%d.jpg'%(p['id'],i))) for i,u in enumerate(mi['photos']))
        parts.append('<div class="media photos">%s</div>'%imgs)
    if mi['video']:
        parts.append('<div class="media video" data-post="%d"><img src="%s" alt="صورة مصغرة للفيديو" loading="lazy"><button class="playbtn" type="button">▶ شاهد الفيديو</button></div>'%(p['id'],esc('../media/v%d.jpg'%p['id'])))
    if mi['doc']:
        parts.append('<div class="media doc"><div class="docname">%s</div><div class="docsize">%s</div><a class="iconbtn" href="%s/%d" target="_blank" rel="noopener">فتح الملف في تيليجرام</a></div>'%(esc(mi['doc']['name']),esc(mi['doc']['size']),CH,p['id']))
    if not parts: return ''
    return '<div class="attach"><h3 class="attach-h">المرفقات</h3>'+''.join(parts)+'</div>'

os.makedirs(SITE+'/posts',exist_ok=True); os.makedirs(SITE+'/topics',exist_ok=True)
os.makedirs(SITE+'/sections',exist_ok=True); os.makedirs(SITE+'/data',exist_ok=True); os.makedirs(SITE+'/media',exist_ok=True)
# ---- post pages
titles=[]
seq=[p['id'] for p in order]
pos={pid:i for i,pid in enumerate(seq)}
for p in posts:
    b='../'
    tid=p['tid']; sid=p['sid']
    crumb='<div class="crumbs"><a href="%sindex.html">الرئيسية</a> / <a href="%ssections/%d.html">%s</a> / <a href="%stopics/%d.html">%s</a></div>'%(b,b,sid,esc(SECNAME[sid]),b,tid,esc(NAMEOF[tid]))
    meta='<div class="artmeta"><span class="tag">%s</span><span>%s</span><span>·</span><span>%s</span><span>·</span><a href="%s/%d" target="_blank" rel="noopener">المنشور الأصلي في القناة</a></div>'%(esc(NAMEOF[tid]),esc(SECNAME[sid]),fmt_date(p['date']),CH,p['id'])
    ph='<div class="print-head"><div class="ph-site">%s</div><div class="ph-crumb">%s · %s</div><div class="ph-title">%s</div></div>'%(NAME,esc(SECNAME[sid]),esc(NAMEOF[tid]),esc(p['title']))
    art='''<article class="article">
    %s
    %s
    <div id="content">
    <h1>%s</h1>
    <div class="abody">
%s
    </div>
    %s
    </div>
  </article>'''%(ph,meta,esc(p['title']),body_html(p),media_block(p))
    i=pos[p['id']]
    prev=order[i-1] if i>0 and order[i-1]['tid']==tid else None
    nxt=order[i+1] if i+1<len(order) and order[i+1]['tid']==tid else None
    pn='<div class="prevnext">%s%s</div>'%(
      ('<a class="prev" href="%d.html"><span>السابق</span><b>%s</b></a>'%(prev['id'],esc(prev['title']))) if prev else '<span></span>',
      ('<a class="next" href="%d.html"><span>التالي</span><b>%s</b></a>'%(nxt['id'],esc(nxt['title']))) if nxt else '')
    src='<div class="srclink">المصدر: <a href="%s/%d" target="_blank" rel="noopener">t.me/alkhalil_1/%d</a> — منشور بتاريخ %s</div>'%(CH,p['id'],p['id'],fmt_date(p['date']))
    body=crumb+'<main class="wrap">'+art+pn+src+'</main>'
    open(SITE+'/posts/%d.html'%p['id'],'w').write(page(b,'%s — %s'%(p['title'],NAME),p['snip'][:150],body,bodyattr=' data-id="%d"'%p['id']))
    titles.append([str(p['id']),p['title'],str(tid),NAMEOF[tid],str(sid),SECNAME[sid],p['snip']])
json.dump(titles,open(SITE+'/data/titles.json','w'),ensure_ascii=False)
print('posts written',len(posts))

# ---- topic pages
for tid,sid,name,tags,kws in TOPICS:
    ps=by_topic.get(tid,[])
    if not ps: continue
    b='../'
    crumb='<div class="crumbs"><a href="%sindex.html">الرئيسية</a> / <a href="%ssections/%d.html">%s</a> / %s</div>'%(b,b,sid,esc(SECNAME[sid]),esc(name))
    head='<div class="sect-head" style="border-bottom-width:3px"><h1 style="font-size:26px;margin:0">%s</h1><span class="n">%s منشورًا</span></div>'%(esc(name),ar(len(ps)))
    lst='<ol class="artlist">'+''.join('<li><a href="%sposts/%d.html">%s</a></li>'%(b,p['id'],esc(p['title'])) for p in ps)+'</ol>'
    body=crumb+'<main class="wrap">'+head+'<p style="color:var(--muted)">%s</p>'%esc(SECDESC[sid])+lst+'</main>'
    open(SITE+'/topics/%d.html'%tid,'w').write(page(b,'%s — %s'%(name,NAME),'%s: %d منشورًا من قناة د. أحمد الخليل'%(name,len(ps)),body))
# ---- section pages
for sid,sname,sdesc in SECTIONS:
    tps=[(tid,n) for tid,sid2,n,t,k in TOPICS if sid2==sid and by_topic.get(tid)]
    if not tps: continue
    b='../'
    tot=sum(len(by_topic[t]) for t,_ in tps)
    crumb='<div class="crumbs"><a href="%sindex.html">الرئيسية</a> / %s</div>'%(b,esc(sname))
    head='<div class="sect-head" style="border-bottom-width:3px"><h1 style="font-size:26px;margin:0">%s</h1><span class="n">%s منشورًا · %s موضوعًا</span></div>'%(esc(sname),ar(tot),ar(len(tps)))
    out=[crumb,'<main class="wrap">',head,'<p style="color:var(--muted)">%s</p>'%esc(sdesc)]
    for tid,n in tps:
        ps=by_topic[tid]
        out.append('<div class="sect-head"><h2 style="font-size:19px"><a href="%stopics/%d.html" style="color:inherit">%s</a></h2><span class="n">%s منشورًا</span></div>'%(b,tid,esc(n),ar(len(ps))))
        out.append('<ol class="artlist">'+''.join('<li><a href="%sposts/%d.html">%s</a></li>'%(b,p['id'],esc(p['title'])) for p in ps)+'</ol>')
    out.append('</main>')
    open(SITE+'/sections/%d.html'%sid,'w').write(page(b,'%s — %s'%(sname,NAME),sdesc,''.join(out)))
# ---- index
b=''
blocks=[]
for sid,sname,sdesc in SECTIONS:
    tps=[(tid,n) for tid,sid2,n,t,k in TOPICS if sid2==sid and by_topic.get(tid)]
    if not tps: continue
    tot=sum(len(by_topic[t]) for t,_ in tps)
    chips=''.join('<a class="chip" href="topics/%d.html">%s <span class="c">%s</span></a>'%(tid,esc(n),ar(len(by_topic[tid]))) for tid,n in tps)
    blocks.append('<div class="sect-head"><h2><a href="sections/%d.html" style="color:inherit">%s</a></h2><span class="n">%s منشورًا</span></div><div class="topic-chips">%s</div>'%(sid,esc(sname),ar(tot),chips))
nposts=len(posts); ntopics=len([t for t in by_topic if by_topic[t]]); nsecs=len([s for s in SECTIONS if any(t[1]==s[0] and by_topic.get(t[0]) for t in TOPICS)])
hero='''<main class="wrap">
  <section class="hero">
    <h1>%s</h1>
    <p class="lead">كل منشورات قناة د. أحمد الخليل العلمية في موسوعة واحدة: %s منشورًا محفوظة كما هي من المصدر، مرتّبة في أقسام ومواضيع، مع بحث فوري وقراءة مريحة على الهاتف.</p>
    <div class="stats">
      <div class="stat"><b>%s</b><span>منشورًا</span></div>
      <div class="stat"><b>%s</b><span>موضوعًا</span></div>
      <div class="stat"><b>%s</b><span>قسمًا</span></div>
    </div>
    <div id="resume"></div>
    <form class="searchbox" role="search" onsubmit="event.preventDefault();location.href='search.html?q='+encodeURIComponent(this.q.value)">
      <input name="q" type="search" placeholder="ابحث في كل المنشورات…" aria-label="بحث في الموسوعة">
      <button class="iconbtn" type="submit" style="height:52px;min-width:52px">بحث</button>
    </form>
  </section>
  %s
</main>'''%(NAME,ar(nposts),ar(nposts),ar(ntopics),ar(nsecs),''.join(blocks))
open(SITE+'/index.html','w').write(page(b,NAME+' — '+SUB,'%s: %s منشورًا من قناة د. أحمد الخليل العلمية، مرتبة في أقسام ومواضيع مع بحث فوري.'%(NAME,ar(nposts)),hero))
print('topics/sections/index done',ntopics,nsecs)

# ---- search page
opts='<option value="all">كل الموقع</option>'
for sid,sname,sdesc in SECTIONS:
    tps=[(tid,n) for tid,sid2,n,t,k in TOPICS if sid2==sid and by_topic.get(tid)]
    if not tps: continue
    opts+='<optgroup label="%s"><option value="g:%d">%s (القسم كله)</option>'%(esc(sname),sid,esc(sname))
    opts+=''.join('<option value="t:%d">— %s</option>'%(tid,esc(n)) for tid,n in tps)+'</optgroup>'
sb='''<main class="wrap">
  <div class="crumbs"><a href="index.html">الرئيسية</a> / البحث</div>
  <h1 class="kufi" style="color:var(--brand);font-size:24px;margin:14px 0 6px">البحث في الموسوعة</h1>
  <div class="searchbox" style="max-width:none">
    <input id="q" type="search" placeholder="اكتب كلمة أو أكثر…" aria-label="كلمة البحث" autofocus>
    <select id="scope" class="iconbtn" style="height:52px">%s</select>
  </div>
  <div id="hist"></div>
  <div class="results" id="results"><div class="empty">اكتب كلمتين على الأقل للبحث في %s منشورًا.</div></div>
</main>'''%(opts,ar(nposts))
open(SITE+'/search.html','w').write(page('','البحث — '+NAME,'بحث فوري في كل منشورات القناة مع تظليل النتائج.',sb))
# ---- favorites
fb='''<main class="wrap">
  <div class="crumbs"><a href="index.html">الرئيسية</a> / المفضلة</div>
  <h1 class="kufi" style="color:var(--brand);font-size:24px;margin:14px 0 6px">المفضلة</h1>
  <h2 class="kufi" style="font-size:18px;color:var(--gold);margin:18px 0 8px">منشورات محفوظة</h2>
  <div class="card" id="favlist"></div>
  <div class="card" style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px">
    <button class="iconbtn" type="button" id="btnExpTxt">تصدير المقتطفات TXT</button>
    <button class="iconbtn" type="button" id="btnPrintFav">طباعة / PDF</button>
    <button class="iconbtn" type="button" id="btnBackup">تصدير نسخة احتياطية</button>
    <button class="iconbtn" type="button" id="btnRestore">استرجاع نسخة</button>
    <input type="file" id="fileRestore" accept="application/json,.json" style="display:none">
  </div>
  <h2 class="kufi" style="font-size:18px;color:var(--gold);margin:22px 0 8px">مقتطفات محفوظة</h2>
  <div id="exlist"></div>
</main>'''
open(SITE+'/favorites.html','w').write(page('','المفضلة — '+NAME,'منشورات ومقتطفات محفوظة على جهازك.',fb))
open(SITE+'/offline.html','w').write('''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>غير متصل</title><link rel="stylesheet" href="./assets/fonts.css?v=v1">
<link rel="stylesheet" href="./assets/style.css?v=v1"></head><body><main class="wrap" style="padding:60px 16px;text-align:center"><h1 style="color:var(--brand)">لا يوجد اتصال بالإنترنت</h1><p>هذه الصفحة لم تُحمَّل بعد على جهازك. افتحها مرة واحدة وأنت متصل، وستعمل بعد ذلك بدون إنترنت.</p><p><a class="iconbtn" href="./index.html">الصفحة الرئيسية</a></p></main></body></html>''')
man={"name":NAME,"short_name":"فهرس الخليل","description":NAME+" — "+SUB,"lang":"ar","dir":"rtl","start_url":"./index.html","scope":"./","display":"standalone","background_color":"#f6f2e8","theme_color":"#0f5c4d","icons":[{"src":"icons/icon-192.png","sizes":"192x192","type":"image/png","purpose":"any maskable"},{"src":"icons/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]}
json.dump(man,open(SITE+'/manifest.webmanifest','w'),ensure_ascii=False,indent=1)
sw=open(SRC+'/sw.js').read().replace("bayan-v7","khalil-v1").replace("'./data/titles.json'","'./data/titles.json','./data/search-index.json'")
open(SITE+'/sw.js','w').write(sw)
# ---- search index
import unicodedata
def norm(s):
    s=re.sub(r'[\u064B-\u0652\u0670\u06D6-\u06ED\u0640]','',s)
    s=re.sub(r'[أإآٱ]','ا',s); s=s.replace('ى','ي').replace('ؤ','و').replace('ئ','ي').replace('ة','ه')
    return s
tokmap={}
for i,p in enumerate(order):
    toks=set(re.findall(r'[\u0621-\u064Aa-zA-Z0-9]{3,}',norm(p['title']+' '+p['text'])))
    for t in toks: tokmap.setdefault(t,[]).append(i)
def enc(ids):
    out=[];prev=0
    for x in ids: out.append((x-prev).__str__() if False else None); prev=x
    prev=0;res=[]
    for x in ids:
        d=x-prev; prev=x
        res.append(_b36(d))
    return ' '.join(res)
D='0123456789abcdefghijklmnopqrstuvwxyz'
def _b36(n):
    if n==0: return '0'
    s=''
    while n: s=D[n%36]+s; n//=36
    return s
idx={'v':sorted(tokmap.keys()),'p':[enc(tokmap[t]) for t in sorted(tokmap.keys())]}
json.dump(idx,open(SITE+'/data/search-index.json','w'),ensure_ascii=False)
print('index tokens',len(idx['v']))
