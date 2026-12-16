/* تطبيق تعديلات لوحة التحكم (D1) على الصفحات الثابتة */
(function(){
  var KEY='ov1', TTL=60000;
  function cached(){ try{ var o=JSON.parse(sessionStorage.getItem(KEY)||'null'); if(o&&Date.now()-o.t<TTL) return o.d; }catch(e){} return null; }
  function store(d){ try{ sessionStorage.setItem(KEY,JSON.stringify({t:Date.now(),d:d})); }catch(e){} }
  function ready(fn){ if(document.readyState!=='loading') fn(); else document.addEventListener('DOMContentLoaded',fn); }
  ready(function(){
    var d=cached();
    if(d){ apply(d); return; }
    fetch('/api/content',{cache:'no-store'}).then(function(r){ return r.ok?r.json():null; }).then(function(j){
      if(!j||!j.sections) return;
      store(j); apply(j);
    }).catch(function(){});
  });
  function setLabel(a,name){
    var c=a.querySelector('.c');
    if(!c){ a.textContent=name; return; }
    for(var i=0;i<a.childNodes.length;i++){ if(a.childNodes[i].nodeType===3){ a.childNodes[i].nodeValue=name+' '; return; } }
    a.insertBefore(document.createTextNode(name+' '),a.firstChild);
  }
  function apply(d){
    var secs={},tops={},posts={},edits=d.edits||{};
    (d.sections||[]).forEach(function(s){ secs[s.id]=s; });
    (d.topics||[]).forEach(function(t){ tops[t.id]=t; });
    (d.posts||[]).forEach(function(p){ posts[p.id]=p; });
    // renames
    document.querySelectorAll('a[href*="sections/"]').forEach(function(a){
      var m=a.getAttribute('href').match(/sections\/(\d+)\.html/); if(!m) return;
      var s=secs[m[1]]; if(s&&s.name) setLabel(a,s.name);
    });
    document.querySelectorAll('a[href*="topics/"]').forEach(function(a){
      var m=a.getAttribute('href').match(/topics\/(\d+)\.html/); if(!m) return;
      var t=tops[m[1]]; if(t&&t.name) setLabel(a,t.name);
    });
    // hidden / deleted posts in lists
    document.querySelectorAll('a[href*="posts/"]').forEach(function(a){
      var m=a.getAttribute('href').match(/posts\/(\d+)\.html/); if(!m) return;
      var p=posts[m[1]];
      if(p && (p.hidden||p.deleted)){ var li=a.closest('li'); if(li) li.remove(); }
    });
    // section / topic page heading + title
    var sfx=(document.title.split(' — ').pop())||'';
    var sid=document.body.getAttribute('data-sid');
    if(sid && secs[sid] && secs[sid].name){
      var sh=document.querySelector('main h1'); if(sh) sh.textContent=secs[sid].name;
      document.title=secs[sid].name+(sfx?' — '+sfx:'');
    }
    var tid=document.body.getAttribute('data-tid');
    if(tid && tops[tid] && tops[tid].name){
      var th=document.querySelector('main h1'); if(th) th.textContent=tops[tid].name;
      document.title=tops[tid].name+(sfx?' — '+sfx:'');
    }
    // single post page
    var id=document.body.getAttribute('data-id');
    if(id){
      var p=posts[id];
      if(p && p.hidden){
        var b=document.createElement('div');
        b.style.cssText='background:#fff3cd;color:#7a5b00;border:1px solid #e6d08a;border-radius:12px;padding:10px 14px;margin:10px 0;font-size:14px';
        b.textContent='هذا المنشور مخفي من العرض العام حسب تعديلات لوحة التحكم.';
        var main=document.querySelector('main'); if(main) main.insertBefore(b,main.firstChild);
      }
      var e=edits[id];
      if(e){
        var h=document.querySelector('article h1'); if(h&&e.title) h.innerHTML=e.title;
        var body=document.querySelector('.abody'); if(body&&e.body) body.innerHTML=e.body;
        if(e.title) document.title=e.title+' — فهرس قناة د. أحمد الخليل';
      }
    }
    // added posts -> append to their topic list
    var added=(d.posts||[]).filter(function(p){ return p.is_new; });
    if(added.length){
      added.forEach(function(p){
        var host=document.querySelector('a[href*="topics/'+p.tid+'.html"]');
        var list=document.querySelector('main ol.artlist');
        if(!host||!list) return;
        if(list.querySelector('a[href*="posts/'+p.id+'.html"]')) return;
        var li=document.createElement('li');
        li.innerHTML='<a href="posts/'+p.id+'.html">'+p.title+'</a>';
        list.appendChild(li);
      });
    }
  }
})();
