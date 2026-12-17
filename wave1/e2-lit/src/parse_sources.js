#!/usr/bin/env node
// Parse the three machine-readable sources into a normalized JSON list.
const fs = require('fs');
const path = require('path');
const dir = path.join(__dirname, '..', 'data');

function stripTags(s){ return s.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'"); }

// --- arXiv Atom XML ---
const ax = fs.readFileSync(path.join(dir,'arxiv-voynich.xml'),'utf8');
const entries = [...ax.matchAll(/<entry>([\s\S]*?)<\/entry>/g)].map(m=>m[1]);
const arxiv = entries.map(e=>{
  const get=(tag)=>{ const r=e.match(new RegExp('<'+tag+'[^>]*>([\\s\\S]*?)<\\/'+tag+'>')); return r?r[1].trim():''; };
  const id=get('id');
  const title=stripTags(get('title')).replace(/\s+/g,' ');
  const pub=get('published');
  const updated=get('updated');
  const summary=stripTags(get('summary')).replace(/\s+/g,' ');
  const authors=[...e.matchAll(/<author>\s*<name>([^<]+)<\/name>/g)].map(a=>a[1]);
  const comment=(e.match(/<arxiv:comment[^>]*>([\s\S]*?)<\/arxiv:comment>/)||[])[1]||'';
  const doi=(e.match(/<arxiv:doi[^>]*>([^<]+)<\/arxiv:doi>/)||[])[1]||'';
  const journal=(e.match(/<arxiv:journal_ref[^>]*>([\s\S]*?)<\/arxiv:journal_ref>/)||[])[1]||'';
  const cats=[...e.matchAll(/<category term="([^"]+)"/g)].map(c=>c[1]);
  return { source:'arxiv', id, title, published:pub, updated, authors, summary, comment:stripTags(comment), doi, journal:stripTags(journal), cats };
});

// --- Crossref JSON ---
const cr = JSON.parse(fs.readFileSync(path.join(dir,'crossref-voynich.json'),'utf8'));
const crossref = cr.message.items.map(it=>{
  const title=(it.title&&it.title[0])||'';
  const issued=(it.issued&&it.issued['date-parts']&&it.issued['date-parts'][0]||[]).join('-');
  const container=(it['container-title']&&it['container-title'][0])||'';
  const authors=(it.author||[]).map(a=>[a.family,a.given].filter(Boolean).join(', '));
  return { source:'crossref', doi:it.DOI, title, issued, container, publishers:it.publisher, type:it.type, authors };
}).filter(x=>/voynich/i.test(x.title));

// --- Google News RSS ---
const nx = fs.readFileSync(path.join(dir,'news-voynich.xml'),'utf8');
const items=[...nx.matchAll(/<item>([\s\S]*?)<\/item>/g)].map(m=>m[1]);
const news = items.map(it=>{
  const t=(it.match(/<title>([\s\S]*?)<\/title>/)||[])[1]||'';
  const pd=(it.match(/<pubDate>([^<]+)<\/pubDate>/)||[])[1]||'';
  const src=(it.match(/<source url="([^"]+)">([^<]+)<\/source>/)||[]);
  return { source:'news', title:stripTags(t), pubDate:pd, outlet:src[2]||'', url:src[1]||'' };
}).filter(x=>{ const d=new Date(x.pubDate); return d>=new Date('2024-01-01') && d<=new Date('2026-12-31'); });

fs.writeFileSync(path.join(dir,'parsed.json'), JSON.stringify({arxiv, crossref, news}, null, 1));
console.log('arxiv entries:', arxiv.length);
console.log('crossref Voynich-titled:', crossref.length, 'of', cr.message.items.length);
console.log('news items 2024-2026:', news.length);
