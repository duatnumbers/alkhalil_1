import {isAdmin,json} from '../_lib/auth.js';
export async function onRequestGet({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const url=new URL(request.url);
  const q=(url.searchParams.get('q')||'').trim();
  const tid=url.searchParams.get('tid');
  const page=Math.max(0,parseInt(url.searchParams.get('page')||'0',10));
  const per=Math.min(100,parseInt(url.searchParams.get('per')||'50',10));
  let where=[],args=[];
  if(q){ where.push('(title LIKE ? OR body LIKE ?)'); args.push('%'+q+'%','%'+q+'%'); }
  if(tid){ where.push('tid = ?'); args.push(parseInt(tid,10)); }
  const w=where.length?('WHERE '+where.join(' AND ')):'';
  const total=(await env.DB.prepare('SELECT COUNT(*) AS n FROM posts '+w).bind(...args).first()).n;
  const rows=(await env.DB.prepare('SELECT id,sid,tid,title,date,source,hidden,updated_at FROM posts '+w+' ORDER BY id DESC LIMIT ? OFFSET ?').bind(...args,per,page*per).all()).results||[];
  return json({total,page,per,rows});
}
export async function onRequestPost({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const b=await request.json();
  const id=b.id||Date.now();
  await env.DB.prepare('INSERT INTO posts(id,sid,tid,title,body,date,source,hidden,updated_at) VALUES(?,?,?,?,?,?,?,?,?)')
    .bind(id,b.sid||0,b.tid||0,b.title||'',b.body||'',b.date||'',b.source||'',b.hidden?1:0,new Date().toISOString()).run();
  return json({ok:true,id});
}
export async function onRequestPut({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const b=await request.json();
  if(!b.id) return json({error:'id required'},400);
  await env.DB.prepare('UPDATE posts SET sid=?,tid=?,title=?,body=?,hidden=?,updated_at=? WHERE id=?')
    .bind(b.sid||0,b.tid||0,b.title||'',b.body||'',b.hidden?1:0,new Date().toISOString(),b.id).run();
  return json({ok:true});
}
export async function onRequestDelete({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const id=parseInt(new URL(request.url).searchParams.get('id')||'0',10);
  if(!id) return json({error:'id required'},400);
  await env.DB.prepare('DELETE FROM posts WHERE id=?').bind(id).run();
  return json({ok:true});
}
