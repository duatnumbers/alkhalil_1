import {isAdmin,json} from '../_lib/auth.js';
export async function onRequestPost({request,env}){
  if(!(await isAdmin(request,env))) return json({error:'unauthorized'},401);
  const db=env.DB;
  await db.batch([
    db.prepare('CREATE TABLE IF NOT EXISTS sections(id INTEGER PRIMARY KEY, name TEXT NOT NULL, descr TEXT, sort INTEGER DEFAULT 0)'),
    db.prepare('CREATE TABLE IF NOT EXISTS topics(id INTEGER PRIMARY KEY, sid INTEGER NOT NULL, name TEXT NOT NULL, descr TEXT, sort INTEGER DEFAULT 0)'),
    db.prepare('CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, sid INTEGER, tid INTEGER, title TEXT, body TEXT, date TEXT, source TEXT, hidden INTEGER DEFAULT 0, updated_at TEXT, orig_title TEXT, orig_body TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT)'),
    db.prepare('CREATE INDEX IF NOT EXISTS idx_posts_tid ON posts(tid)'),
  ]);
  const meta=await (await fetch(new URL('/data/meta.json',request.url))).json();
  const stmts=[];
  for(const s of meta.sections) stmts.push(db.prepare('INSERT OR REPLACE INTO sections(id,name,descr,sort) VALUES(?,?,?,?)').bind(s.id,s.name,s.descr||'',s.sort||0));
  for(const t of meta.topics) stmts.push(db.prepare('INSERT OR REPLACE INTO topics(id,sid,name,descr,sort) VALUES(?,?,?,?,?)').bind(t.id,t.sid,t.name,t.descr||'',t.sort||0));
  if(stmts.length) await db.batch(stmts);
  let inserted=0;
  for(let i=1;i<=6;i++){
    const rows=await (await fetch(new URL('/data/seed/chunk-'+i+'.json',request.url))).json();
    const batch=[];
    for(const p of rows){
      batch.push(db.prepare('INSERT INTO posts(id,sid,tid,title,body,date,source,orig_title,orig_body) VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING').bind(p.id,p.sid,p.tid,p.title,p.body,p.date||'',p.source||'',p.title,p.body));
      if(batch.length===40){ await db.batch(batch); inserted+=batch.length; batch.length=0; }
    }
    if(batch.length){ await db.batch(batch); inserted+=batch.length; }
  }
  const c=await db.prepare('SELECT COUNT(*) AS n FROM posts').first();
  return json({ok:true,inserted,posts:c?c.n:0});
}
