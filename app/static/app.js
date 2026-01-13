(function(){
  const greetEl = document.querySelector('[data-greeting]');
  if(greetEl){
    const h = new Date().getHours();
    const label = (h<12) ? "Good morning" : (h<18) ? "Good afternoon" : "Good evening";
    greetEl.textContent = label + " 👋";
  }

  function relTime(date){
    const s = Math.floor((Date.now() - date.getTime())/1000);
    if(s<30) return "just now";
    if(s<90) return "a minute ago";
    const m = Math.floor(s/60);
    if(m<60) return m + " min ago";
    const h = Math.floor(m/60);
    if(h<24) return h + "h ago";
    const d = Math.floor(h/24);
    return d + "d ago";
  }

  document.querySelectorAll('time[data-iso]').forEach(t=>{
    const iso = t.getAttribute('data-iso');
    const d = new Date(iso);
    if(!isNaN(d.getTime())){
      t.textContent = relTime(d);
      t.title = d.toLocaleString();
    }
  });

  const q = document.querySelector('[data-filter]');
  const list = document.querySelector('[data-list]');
  if(q && list){
    q.addEventListener('input', ()=>{
      const term = q.value.trim().toLowerCase();
      list.querySelectorAll('[data-item]').forEach(el=>{
        const text = (el.getAttribute('data-text') || '').toLowerCase();
        el.style.display = text.includes(term) ? '' : 'none';
      });
    });
  }
})();
