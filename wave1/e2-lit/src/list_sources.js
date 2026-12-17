const fs=require('fs');const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
console.log('=== ARXIV ===');
d.arxiv.forEach(a=>console.log(a.published.slice(0,10), '|', a.id.split('/abs/')[1], '|', a.authors.join('; '), '|', a.title));
console.log('\n=== CROSSREF 2024-2026 (Voynich in title) ===');
d.crossref.filter(c=>c.issued>='2024').forEach(c=>console.log(c.issued, '|', c.type, '|', c.container.slice(0,40), '|', c.title.slice(0,110), '|', c.doi));
console.log('\n=== CROSSREF pre-2024 count ===', d.crossref.filter(c=>c.issued<'2024').length);
console.log('\n=== NEWS 2024-2026 ===');
d.news.forEach(n=>console.log(n.pubDate.slice(0,16), '|', n.outlet, '|', n.title.slice(0,100)));