import {token,json,authCookie} from '../_lib/auth.js';
export async function onRequestPost({request,env}){
  let body={};
  try{ body=await request.json(); }catch(e){}
  const pw=(body.password||'').trim();
  if(!env.ADMIN_PASSWORD) return json({ok:false,error:'لم تُضبط كلمة السر على الخادم بعد'},500);
  if(pw!==env.ADMIN_PASSWORD) return json({ok:false,error:'كلمة السر غير صحيحة'},401);
  return json({ok:true},{200,headers:{'Set-Cookie':authCookie(await token(env))}});
}
