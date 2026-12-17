const fs=require('fs');const d=JSON.parse(fs.readFileSync('../data/parsed.json','utf8'));
const recent=d.arxiv.filter(a=>a.published>='2024');
for(const a of recent){ console.log('\n===',a.published.slice(0,10),a.id.split('/abs/')[1],'|',a.authors.join('; '));
console.log('T:',a.title); console.log('S:',a.summary.slice(0,700)); }