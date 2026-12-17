const fs=require('fs');const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const withAbs=d.message.items.filter(i=>i.abstract).length;
console.log('items:',d.message.items.length,'with abstract:',withAbs);
d.message.items.filter(i=>i.abstract && /voynich/i.test((i.title||[''])[0])).slice(0,3).forEach(i=>console.log('---',i.DOI,(i.title||[''])[0].slice(0,80),'\n',i.abstract.replace(/<[^>]+>/g,'').slice(0,300)));