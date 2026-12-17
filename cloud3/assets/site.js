
(function(){
  var root=document.documentElement;

  /* 主题：纸 / 墨 */
  var tBtns=[].slice.call(document.querySelectorAll('.theme button'));
  function applyTheme(t){
    root.setAttribute('data-theme',t);
    tBtns.forEach(function(b){b.classList.toggle('on',b.dataset.theme===t);
      b.setAttribute('aria-pressed',b.dataset.theme===t?'true':'false');});
    try{localStorage.setItem('cloud3-theme',t)}catch(e){}
  }
  var savedTheme=null;
  try{savedTheme=localStorage.getItem('cloud3-theme')}catch(e){}
  var qp=null;
  try{qp=new URLSearchParams(location.search).get('theme')}catch(e){}
  applyTheme(qp||savedTheme||'paper');
  tBtns.forEach(function(b){b.addEventListener('click',function(){applyTheme(b.dataset.theme)})});

  /* 字号 */
  var fBtns=[].slice.call(document.querySelectorAll('.fs button'));
  try{var f=localStorage.getItem('cloud3-fs');if(f)root.setAttribute('data-fs',f);}catch(e){}
  fBtns.forEach(function(b){
    b.classList.toggle('on',b.dataset.fs===(root.getAttribute('data-fs')||'m'));
    b.addEventListener('click',function(){
      root.setAttribute('data-fs',b.dataset.fs);
      try{localStorage.setItem('cloud3-fs',b.dataset.fs)}catch(e){}
      fBtns.forEach(function(x){x.classList.toggle('on',x===b)});
    });
  });

  /* 进度线 */
  var rail=document.querySelector('.rail');
  function onScroll(){
    if(!rail)return;
    var h=document.documentElement,max=h.scrollHeight-h.clientHeight;
    rail.style.width=(max>0?(h.scrollTop/max*100):0)+'%';
  }
  addEventListener('scroll',onScroll,{passive:true});onScroll();

  /* 目录高亮 */
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  var heads=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))}).filter(Boolean);
  if(heads.length&&'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){
        if(!e.isIntersecting)return;
        links.forEach(function(l){l.classList.remove('on')});
        var a=links.find(function(l){return l.getAttribute('href')==='#'+e.target.id});
        if(a)a.classList.add('on');
      });
    },{rootMargin:'-10% 0px -78% 0px'});
    heads.forEach(function(h){io.observe(h)});
  }
})();
