(() => {
  'use strict';
  const $ = key => document.querySelector(key);
  const all = key => Array.from(document.querySelectorAll(key));
  const replace=(id,val)=>{
    const url=new URL(location.href);
    if(!val || val==='All')url.searchParams.delete(id);else url.searchParams.set(id,val);
    if(url.href!==location.href){try{history.replaceState(null,'',url.href);}catch{}}
  };
  const read=(id)=>new URL(location.href).searchParams.get(id);
  const filters=$('#filters');
  if(filters){
    const rows=all('.entry'), wrap=$('#entries'), noResults=$('#no-results');
    const input=key=>filters.elements.namedItem(key);
    const keys=['q','year','type','order','open'];
    const norm=s=>s.toLocaleLowerCase('en-US').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[’‘']/g,'').replace(/[^0-9a-z]+/g,' ').trim();
    let visible=[],lastOrder='';
    function apply(){
      const q=norm(input('q').value);
      const tokens=q.split(' ').filter(Boolean);
      const year=input('year').value,kind=input('type').value,hasLink=input('open').checked;
      const order=input('order').value||'last';
      if(order!==lastOrder){
        rows.sort((a,b)=>order==='abc'?a.dataset.title.localeCompare(b.dataset.title,'en',{numeric:true}):(Number(a.dataset.n)-Number(b.dataset.n))*(order==='first'?1:-1));
        for (const el of rows)wrap.append(el);
        lastOrder=order;
      }
      visible=rows.filter(row=>{
        const d=row.dataset;
        const parts=norm(d.key);
        const match=tokens.every(t=>/^\d+$/.test(t)?parts.split(' ').includes(String(Number(t))):parts.includes(t));
        const ok=match&&(!year||year===d.year)&&(!kind||d.type.split(' ').includes(kind))&&(!hasLink||d.link==='1');
        row.hidden=!ok;
        return ok;
      });
      noResults.hidden=!!visible.length;
      $('#surprise').disabled=!visible.length;
      $('#found').textContent=visible.length+(visible.length===1?' project':' projects');
      for(const key of keys){
        const v=key==='open'?(hasLink?'1':''):key==='order'&&order==='last'?'':input(key).value;
        replace(key,v);
      }
    }
    function init(){
      for (const key of keys){
        const v=read(key);
        if(key==='open'){input(key).checked=v==='1';continue;}
        if(v!==null&&(key==='q'||[...input(key).options].some(o=>o.value===v)))input(key).value=v;
      }
      apply();
    }
    filters.addEventListener('input',apply);
    filters.addEventListener('submit',e=>{e.preventDefault();apply();if(visible.length===1)visible[0].focus();});
    filters.addEventListener('reset',()=>requestAnimationFrame(apply));
    input('q').addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        event.preventDefault();
        input('q').value = '';
        apply();
      }
    });
    $('#reset-archive').addEventListener('click',()=>{filters.reset();input('q').focus();});
    $('#surprise').addEventListener('click',()=>{if(visible.length)location.assign(visible[Math.floor(Math.random()*visible.length)].href);});
    filters.hidden = false;
    init();
    filters.addEventListener('change', apply);
    window.addEventListener('pageshow', event => { if (event.persisted) apply(); });
    const reveal=()=>{
      const target=rows.find(row=>'#'+row.id===location.hash);
      if(target && target.hidden){filters.reset(); apply();target.scrollIntoView({block:'center'});}
    };
    reveal();
    window.addEventListener('hashchange',reveal);
  }
})();
