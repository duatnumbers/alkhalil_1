import {isAdmin,json} from '../_lib/auth.js';
export async function onRequestGet({env}){
  const r=(await env.DB.prepare('SELECT id,name,descr,sort FROM sections ORDER BY sort,id').all()).results||[];
  return json({rows:r});
}
export async function onRequestPost({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const b=await request.json();
  const id=b.id||Date.now();
  await env.DB.prepare('INSERT INTO sections(id,name,descr,sort) VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,descr=excluded.descr,sort=excluded.sort')
    .bind(id,b.name||'قسم جديد',b.descr||'',b.sort||0).run();
  return json({ok:true,id});
}
export async function onRequestDelete({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const id=parseInt(new URL(request.url).searchParams.get('id')||'0',10);
  await env.DB.prepare('DELETE FROM sections WHERE id=?').bind(id).run();
  return json({ok:true});
}
