import {isAdmin,json} from '../_lib/auth.js';
export async function onRequestGet({env}){
  const r=(await env.DB.prepare('SELECT id,sid,name,descr,sort FROM topics ORDER BY sid,sort,id').all()).results||[];
  return json({rows:r});
}
export async function onRequestPost({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const b=await request.json();
  const id=b.id||Date.now();
  await env.DB.prepare('INSERT INTO topics(id,sid,name,descr,sort) VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET sid=excluded.sid,name=excluded.name,descr=excluded.descr,sort=excluded.sort')
    .bind(id,b.sid||0,b.name||'موضوع جديد',b.descr||'',b.sort||0).run();
  return json({ok:true,id});
}
export async function onRequestDelete({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const id=parseInt(new URL(request.url).searchParams.get('id')||'0',10);
  await env.DB.prepare('DELETE FROM topics WHERE id=?').bind(id).run();
  return json({ok:true});
}
