
const prog=document.getElementById('prog');
if(prog){addEventListener('scroll',()=>{const h=document.documentElement;
  const p=h.scrollTop/(h.scrollHeight-h.clientHeight||1);prog.style.width=(p*100)+'%';},{passive:true});}
const links=[...document.querySelectorAll('.toc a')];
const heads=links.map(a=>document.querySelector(a.getAttribute('href'))).filter(Boolean);
if(heads.length){const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){
  links.forEach(l=>l.classList.remove('active'));
  const a=links.find(l=>l.getAttribute('href')==='#'+e.target.id); if(a)a.classList.add('active');}});},
  {rootMargin:'-15% 0px -75% 0px'});heads.forEach(h=>io.observe(h));}
