(()=>{
const by=id=>document.getElementById(id), key="mlops-v1", inputs=[...document.querySelectorAll("input[data-key]")];
if(location.protocol==="file:"){by("bundle").hidden=true}
by("export").onclick=()=>{
 const completed=inputs.filter(x=>x.checked).map(x=>x.dataset.key);
 const blob=new Blob([JSON.stringify({course:"mlops001",completed})],{type:"application/json"});
 const link=document.createElement("a");link.href=URL.createObjectURL(blob);link.download="mlops-progress.json";link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000)
};
by("import").onclick=()=>by("file").click();
by("file").onchange=async e=>{
 try{
 const f=e.target.files[0];if(!f||f.size>20000)throw Error();
 const data=JSON.parse(await f.text());
 if(data.course!=="mlops001"||!Array.isArray(data.completed))throw Error();
 const state=JSON.parse(localStorage.getItem(key)||"{}");
 const matched=inputs.filter(x=>data.completed.includes(x.dataset.key));
 for(const box of matched)state[box.dataset.key]=true;
 localStorage.setItem(key,JSON.stringify(state));
 for(const box of matched)box.checked=true;
 refresh();by("message").textContent="Imported "+matched.length+" checkmarks. Existing progress kept.";
 }catch{by("message").textContent="Could not import. Choose an exported MLOps progress file and allow browser storage."}
 e.target.value="";
};
})();