import {isAdmin,json} from '../_lib/auth.js';
export async function onRequestGet({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const id=parseInt(new URL(request.url).searchParams.get('id')||'0',10);
  const row=await env.DB.prepare('SELECT * FROM posts WHERE id=?').bind(id).first();
  return json({row:row||null});
}
