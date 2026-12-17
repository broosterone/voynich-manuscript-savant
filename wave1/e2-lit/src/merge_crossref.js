const fs=require('fs');
const all=[];
for (const f of ['crossref-voynich.json','crossref-voynich-2024plus.json']){
  const d=JSON.parse(fs.readFileSync('../data/'+f,'utf8'));
  for(const it of d.message.items) all.push(it);
}
const seen=new Map();
for(const it of all){ if(!seen.has(it.DOI)) seen.set(it.DOI,it); }
const items=[...seen.values()].filter(i=>/voynich/i.test(((i.title||[''])[0])));
const recent=items.filter(i=>{const y=((i.issued||{})['date-parts']||[[0]])[0][0]||0; return y>=2024;});
recent.sort((a,b)=>JSON.stringify(a.issued).localeCompare(JSON.stringify(b.issued)));
console.log('total unique Voynich-titled:',items.length,'| 2024+:',recent.length);
for(const i of recent){
  const title=(i.title||[''])[0]; const cont=(i['container-title']||[''])[0]||''; const y=((i.issued||{})['date-parts']||[['?']])[0].join('-');
  const abs=i.abstract?i.abstract.replace(/<[^>]+>/g,' ').replace(/&lt;[^&]+&gt;/g,' ').replace(/\s+/g,' ').trim().slice(0,260):'';
  console.log('\n##', y,'|',i.type,'|',cont.slice(0,60),'|',i.DOI);
  console.log('T:',title);
  if(abs) console.log('A:',abs);
}
fs.writeFileSync('../data/crossref-2024plus-merged.json', JSON.stringify(recent,null,1));