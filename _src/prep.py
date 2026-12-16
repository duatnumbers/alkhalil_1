import json,re,html,collections
d=json.load(open('posts.json'))
EMOJI=re.compile(r'<i class="emoji"[^>]*>\s*<b>(.*?)</b>\s*</i>',re.S)
def clean_html(h):
    h=EMOJI.sub(lambda m:m.group(1),h)
    h=re.sub(r'<br\s*/?>','\n',h)
    h=re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>',lambda m:'<a href="%s">%s</a>'%(html.escape(html.unescape(m.group(1)),quote=True),m.group(2)),h,flags=re.S)
    h=re.sub(r'<(/?(b|i|u|s|code|pre|blockquote))>','<\\1>',h)
    h=re.sub(r'<(?!/?(b|i|u|s|code|pre|blockquote|a)\b)[^>]*>','',h)
    return h.strip()
def plain(h):
    t=re.sub(r'<[^>]+>','',h)
    t=html.unescape(t).replace('\u200f','').replace('\u200e','').replace('\u2066','').replace('\u2069','')
    return t
out=[]
for p in d:
    if not p['text'].strip(): continue
    h=clean_html(p['text']); t=plain(h)
    if not t.strip(): continue
    out.append({'id':p['id'],'date':p['date'],'html':h,'text':t,'media':p['media']})
json.dump(out,open('clean.json','w'),ensure_ascii=False)
print('posts',len(out))
print('media counts',collections.Counter(tuple(x['media']) for x in out).most_common(8))
# title candidate = first non-empty line, trimmed
def title(t):
    for line in t.split('\n'):
        line=' '.join(line.split())
        if line: return line
    return ''
tl=[title(x['text']) for x in out]
print('title len', sum(len(x) for x in tl)/len(tl))
for x in out[1000:1060]:
    print(x['id'],'|',title(x['text'])[:90],'|',x['media'])
