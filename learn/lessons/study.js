(()=>{
const n=Number(location.pathname.match(/(\d\d)\.html$/)[1]),id=i=>String(i).padStart(2,'0');
const top=document.createElement('nav');top.className='top';
top.innerHTML='<a href="../index.html">← Study guide</a><span class="toc">'+Array.from({length:8},(_,i)=>'<a '+(n===i+1?'aria-current="page"':'')+' href="'+id(i+1)+'.html">'+id(i+1)+'</a>').join('')+'</span>';
document.body.prepend(top);
const end=document.createElement('nav');end.className='next';end.innerHTML='<a href="../index.html">All classes</a>'+(n<8?'<a href="'+id(n+1)+'.html">Class '+id(n+1)+' →</a>':'<a href="../index.html#study-tools">Study tools</a>');document.body.append(end);
document.querySelectorAll('table').forEach(t=>{const d=document.createElement('div');d.className='scroll';t.before(d);d.append(t)});
document.querySelectorAll('pre').forEach(p=>{const b=document.createElement('button');b.className='copy';b.textContent='Copy';p.before(b);b.onclick=async()=>{try{await navigator.clipboard.writeText(p.textContent);b.textContent='Copied'}catch{const r=document.createRange();r.selectNodeContents(p);getSelection().removeAllRanges();getSelection().addRange(r);b.textContent='Ctrl+C'}}});
})();
