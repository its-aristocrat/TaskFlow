const state={filter:"all",search:""};
const $=s=>document.querySelector(s), tasksEl=$("#tasks");
const labels={todo:"К выполнению",in_progress:"В работе",done:"Завершено"};
const priorities={low:"Низкий",medium:"Средний",high:"Высокий"};
async function api(url,options={}){const r=await fetch(url,{headers:{"Content-Type":"application/json"},...options});const d=await r.json();if(!r.ok)throw Error(d.error||"Ошибка запроса");return d}
function esc(s=""){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[c]))}
function date(s){if(!s)return "Без срока";const [y,m,d]=s.split("-");return `${d}.${m}.${y}`}
async function refresh(){try{const p=new URLSearchParams();if(state.filter!=="all")p.set("status",state.filter);if(state.search)p.set("search",state.search);
const [list,stats]=await Promise.all([api(`/api/tasks?${p}`),api("/api/stats")]);render(list);
$("#total").textContent=stats.total;$("#todo").textContent=stats.todo;$("#progress").textContent=stats.in_progress;$("#done").textContent=stats.done;$("#count").textContent=`${list.length} задач`;
}catch(e){tasksEl.innerHTML=`<div class="empty">${esc(e.message)}</div>`}}
function render(list){if(!list.length){tasksEl.innerHTML='<div class="empty"><div>✧</div><b>Здесь пока пусто</b><small>Создай задачу — и твой план появится здесь.</small></div>';return}
tasksEl.innerHTML=list.map(t=>`<article class="task"><div><div class="task-title">${esc(t.title)}</div>${t.description?`<div class="desc">${esc(t.description)}</div>`:""}</div><div><span class="tag ${t.priority}">${priorities[t.priority]}</span></div><div><span class="tag status ${t.status}">${labels[t.status]}</span><div class="date">${date(t.due_date)}</div></div><div class="actions"><button class="mini" data-action="next" data-id="${t.id}" title="Следующий статус">↻</button><button class="mini" data-action="delete" data-id="${t.id}" title="Удалить">×</button></div></article>`).join("")}
function open(){ $("#form").reset();$("#error").textContent="";$("#modal").hidden=false;$("#form").elements.title.focus()}
function close(){ $("#modal").hidden=true}
$("#open").onclick=open;$("#close").onclick=close;$("#cancel").onclick=close;$("#modal").addEventListener("click",e=>{if(e.target.id==="modal")close()});
$("#form").addEventListener("submit",async e=>{e.preventDefault();const data=Object.fromEntries(new FormData(e.currentTarget));try{await api("/api/tasks",{method:"POST",body:JSON.stringify(data)});close();refresh()}catch(err){$("#error").textContent=err.message}});
tasksEl.addEventListener("click",async e=>{const b=e.target.closest("button[data-action]");if(!b)return;try{if(b.dataset.action==="delete"){if(!confirm("Удалить задачу?"))return;await api(`/api/tasks/${b.dataset.id}`,{method:"DELETE"})}else{const label=b.closest(".task").querySelector(".status").textContent;const current=Object.keys(labels).find(k=>labels[k]===label);const next={todo:"in_progress",in_progress:"done",done:"todo"}[current];await api(`/api/tasks/${b.dataset.id}`,{method:"PATCH",body:JSON.stringify({status:next})})}refresh()}catch(err){alert(err.message)}});
function filter(f){state.filter=f;document.querySelectorAll("[data-filter]").forEach(b=>{b.classList.toggle("selected",b.classList.contains("pill")&&b.dataset.filter===f);if(b.classList.contains("nav"))b.classList.toggle("active",b.dataset.filter===f)});refresh()}
document.querySelectorAll("[data-filter]").forEach(b=>b.addEventListener("click",()=>filter(b.dataset.filter)));
let timer;$("#search").addEventListener("input",e=>{clearTimeout(timer);state.search=e.target.value.trim();timer=setTimeout(refresh,250)});refresh();
