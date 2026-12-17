
/* 阅读进度 + 目录高亮 + 字号 */
(function(){
  var rail=document.querySelector('.rail');
  function onScroll(){
    if(!rail)return;
    var h=document.documentElement;
    var max=h.scrollHeight-h.clientHeight;
    rail.style.width=(max>0?(h.scrollTop/max*100):0)+'%';
  }
  addEventListener('scroll',onScroll,{passive:true});onScroll();

  var links=[].slice.call(document.querySelectorAll('.toc a'));
  var heads=links.map(function(a){var id=a.getAttribute('href').slice(1);
    return document.getElementById(id);}).filter(Boolean);
  if(heads.length&&'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){
        if(!e.isIntersecting)return;
        links.forEach(function(l){l.classList.remove('on')});
        var a=links.find(function(l){return l.getAttribute('href')==='#'+e.target.id});
        if(a)a.classList.add('on');
      });
    },{rootMargin:'-12% 0px -76% 0px'});
    heads.forEach(function(h){io.observe(h)});
  }

  var root=document.documentElement, btns=[].slice.call(document.querySelectorAll('.fs button'));
  try{var saved=localStorage.getItem('cloud3-fs'); if(saved)root.setAttribute('data-fs',saved);}catch(e){}
  btns.forEach(function(b){
    var cur=root.getAttribute('data-fs')||'m';
    b.classList.toggle('on',b.dataset.fs===cur);
    b.addEventListener('click',function(){
      root.setAttribute('data-fs',b.dataset.fs);
      try{localStorage.setItem('cloud3-fs',b.dataset.fs)}catch(e){}
      btns.forEach(function(x){x.classList.toggle('on',x===b)});
    });
  });
})();
