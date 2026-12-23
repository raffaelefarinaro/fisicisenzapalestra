const input=document.querySelector('input'), topic=document.querySelector('select');
const normalize=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'');
const rows=[...document.querySelectorAll('.rows a')].map(a=>[a,normalize(a.textContent)]);
function filter(){
  let count=0;
  const q=normalize(input.value.trim());
  for(const [a,text] of rows){
    a.hidden=!!((topic.value&&topic.value!==a.dataset.topic)||!text.includes(q));
    if(!a.hidden) count++;
  }
  document.querySelector('#count').textContent=count;
  document.querySelector('#empty').hidden=!!count;
}
const query=new URLSearchParams(location.search);
input.value=query.get('q')||'';
topic.value=query.get('topic')||'';
input.oninput=topic.onchange=filter;
window.addEventListener('pageshow',filter);
