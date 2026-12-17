const fs=require('fs');const items=JSON.parse(fs.readFileSync('../data/crossref-2024plus-merged.json','utf8'));
for(const i of items){
  const title=(i.title||[''])[0].replace(/<[^>]+>/g,'').slice(0,70);
  const y=((i.issued||{})['date-parts']||[['?']])[0].join('-');
  const auth=(i.author||[]).map(a=>a.family).join('; ')||'-';
  console.log(y,'|',(i['is-referenced-by-count']||0),'cit |',auth.slice(0,40),'|',title,'|',i.DOI);
}