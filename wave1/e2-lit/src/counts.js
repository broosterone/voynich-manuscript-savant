const fs=require('fs');
const nx=fs.readFileSync('../data/news-voynich.xml','utf8');
const total=[...nx.matchAll(/<item>/g)].length;
const d=JSON.parse(fs.readFileSync('../data/parsed.json','utf8'));
console.log('RSS total items:',total,'| 2024-2026:',d.news.length);
const byYear={}; d.news.forEach(n=>{const y=n.pubDate.slice(12,16);byYear[y]=(byYear[y]||0)+1}); console.log(byYear);
const ar=d.arxiv; console.log('arXiv total:',ar.length,'| 2024-2026:',ar.filter(a=>a.published>='2024').length);
const cr=JSON.parse(fs.readFileSync('../data/crossref-2024plus-merged.json','utf8')); console.log('Crossref 2024+ Voynich-titled:',cr.length);