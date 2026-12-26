try { sessionStorage.setItem('molight.locale', document.documentElement.lang) } catch {}
const menu=document.querySelector('button[aria-controls="nav"]'),nav=document.querySelector('nav')
function toggle(open){menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)}
menu.onclick=()=>toggle(!nav.classList.contains('open'))
document.addEventListener('keydown',ev=>{if(ev.key==='Escape')toggle(false)})
const input=document.querySelector('input')
if(input){
 const filters=[...document.querySelectorAll('select')],rows=[...document.querySelectorAll('article')]
 function run(){
  const words=input.value.toLowerCase().trim().split(/\s+/)
  let count=0
  for(const el of rows){
   el.hidden=!words.every(w=>el.dataset.search.toLowerCase().includes(w))||filters.some(f=>f.value&&(f.dataset.filter==='area'?!el.dataset.area.split(' ').includes(f.value):el.dataset[f.dataset.filter]!==f.value))
   if(!el.hidden)count++
  }
  document.querySelector('output').textContent=document.documentElement.lang==='zh'?count+' 条结果':count+' result'+(count===1?'':'s')
 }
 input.oninput=run
 filters.forEach(f=>f.onchange=run)
 run()
}
if(location.pathname==='/'&&['#about','#activity','#contact','#research','#publications'].includes(location.hash)&&location.hash!=='#top')location.replace('/academic/'+location.hash)
