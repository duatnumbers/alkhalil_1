export async function token(env){
  const enc=new TextEncoder();
  const key=await crypto.subtle.importKey('raw',enc.encode(env.ADMIN_PASSWORD||'change-me'),{name:'HMAC',hash:'SHA-256'},false,['sign']);
  const sig=await crypto.subtle.sign('HMAC',key,enc.encode('alkhalil-admin-v1'));
  return [...new Uint8Array(sig)].map(b=>b.toString(16).padStart(2,'0')).join('');
}
export function cookie(req,name){
  const c=req.headers.get('Cookie')||'';
  const m=c.match(new RegExp('(?:^|; )'+name+'=([^;]+)'));
  return m?m[1]:'';
}
export async function isAdmin(req,env){
  const t=cookie(req,'al');
  if(!t) return false;
  return t===await token(env);
}
export function json(data,status=200,headers={}){
  return new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store',...headers}});
}
export function authCookie(t){
  return 'al='+t+'; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=43200';
}
