import {json} from '../_lib/auth.js';
export async function onRequestGet({env}){
  const db=env.DB;
  if(!db) return json({sections:[],topics:[],posts:[],edits:{}});
  const sections=(await db.prepare('SELECT id,name,descr,sort FROM sections ORDER BY sort,id').all()).results||[];
  const topics=(await db.prepare('SELECT id,sid,name,descr,sort FROM topics ORDER BY sid,sort,id').all()).results||[];
  const posts=(await db.prepare('SELECT id,sid,tid,title,hidden,updated_at FROM posts ORDER BY id').all()).results||[];
  const edited=(await db.prepare('SELECT id,title,body FROM posts WHERE updated_at IS NOT NULL').all()).results||[];
  const edits={};
  for(const e of edited) edits[e.id]={title:e.title,body:e.body};
  return json({sections,topics,posts,edits},{200,headers:{'Cache-Control':'public, max-age=60'}});
}
