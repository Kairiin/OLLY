(function(){
  /* Google Analytics clicks on every page (gtag exists only when GA is built in and consent rules apply):
     phone and email links, and every "Küsi pakkumist" link with where on the page it sat */
  var LOC=[['.nav-cta,.menu-panel,nav','header'],['.hero-shell,.hero','hero'],['header','header'],['.cat-hero','category_hero'],['.vacts','product'],['.cta','banner'],['.who-links','intro'],['footer','footer']];
  document.addEventListener('click',function(e){
    if(!window.gtag||!e.target.closest)return;
    var a=e.target.closest('a[href]');if(!a)return;
    var h=a.getAttribute('href');
    if(/^(tel|mailto):/.test(h)){gtag('event',h.indexOf('tel:')===0?'click_phone':'click_email',{link_url:a.href,page_location:location.pathname});return}
    if(h.indexOf('kusi-pakkumist')<0)return;
    var loc='content';for(var i=0;i<LOC.length;i++)if(a.closest(LOC[i][0])){loc=LOC[i][1];break}
    gtag('event','quote_cta_click',{location:loc,page_location:location.pathname});
  });
  /* in-page links (#id) scroll themselves: some embedded previews break plain hash navigation */
  /* arriving with #id in the address: scroll there once the page is laid out */
  addEventListener('load',function(){
    var t=location.hash&&document.getElementById(location.hash.slice(1));
    if(t)setTimeout(function(){t.scrollIntoView({block:'start'})},60);
  });
  document.addEventListener('click',function(e){
    var a=e.target.closest('a[href^="#"]'),id=a&&a.getAttribute('href').slice(1),t=id&&document.getElementById(id);
    if(!t)return;
    e.preventDefault();
    t.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'});
    if(history.replaceState)history.replaceState(null,'','#'+id);
  });
  var html=document.documentElement,btn=document.getElementById('burger'),panel=document.getElementById('menuPanel');
  if(!btn||!panel)return;
  var mq=window.matchMedia('(min-width:981px)'),last=window.scrollY;
  function setOpen(o){
    panel.classList.toggle('open',o); btn.setAttribute('aria-expanded',o?'true':'false');
    btn.setAttribute('aria-label',o?'Sulge menüü':'Ava menüü'); panel.setAttribute('aria-hidden',o?'false':'true');
    [].forEach.call(panel.querySelectorAll('a,button'),function(a){a.tabIndex=o?0:-1});
  }
  setOpen(false);
  /* chevron buttons open the sub-links of Tooted and Ettevõttest */
  [].forEach.call(panel.querySelectorAll('.menu-toggle'),function(t){
    t.addEventListener('click',function(){
      var o=t.getAttribute('aria-expanded')!=='true',m=document.getElementById(t.getAttribute('aria-controls'));
      t.setAttribute('aria-expanded',o?'true':'false'); if(m)m.hidden=!o;
    });
  });
  btn.addEventListener('click',function(){setOpen(!panel.classList.contains('open'))});
  panel.addEventListener('click',function(e){if(e.target.closest('a'))setOpen(false)});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&panel.classList.contains('open')){setOpen(false);btn.focus()}});
  document.addEventListener('click',function(e){if(panel.classList.contains('open')&&!e.target.closest('.nav-l'))setOpen(false)});
  function compact(c){if(html.classList.contains('nav-compact')===c)return;if(c)measure();html.classList.toggle('nav-compact',c);if(c)setOpen(false)}
  /* the links' real width, so the morph animates exactly that far (CSS --pill-w); measured while the links are shown */
  var pill=document.querySelector('nav.top .pill');
  function measure(){if(pill&&!html.classList.contains('nav-compact'))pill.style.setProperty('--pill-w',pill.scrollWidth+'px')}
  measure();window.addEventListener('resize',measure);
  /* direction needs some travel before the header changes: a small trackpad wobble does not flip it back and forth */
  var run=0;
  function onScroll(){
    var y=window.scrollY,dy=y-last;
    html.classList.toggle('nav-scrolled',y>40);
    run=(dy>0)===(run>0)?run+dy:dy;
    if(y<=40)compact(false);
    else if(run>24)compact(true);
    else if(run<-60&&mq.matches)compact(false);
    last=y;
  }
  window.addEventListener('scroll',onScroll,{passive:true}); onScroll();
})();
/* Cookie consent (only built with Google Analytics): asks once, the answer is kept in localStorage; "Küpsiste seaded" in the footer asks again. */
(function(){
  var box=document.getElementById('consent');if(!box)return;
  var get=function(){try{return localStorage.getItem('olly-consent')}catch(e){return null}};
  if(!get())box.hidden=false;
  box.addEventListener('click',function(e){
    var b=e.target.closest('[data-consent]');if(!b)return;
    var v=b.getAttribute('data-consent');
    try{localStorage.setItem('olly-consent',v)}catch(e){}
    if(v==='granted'){if(window.ollyGA)ollyGA()}  // Google loads only now
    else if(window.gtag)gtag('consent','update',{analytics_storage:'denied'});  // withdrawn: stops collecting at once
    box.hidden=true;
  });
  document.addEventListener('click',function(e){
    if(!e.target.closest('[data-consent-open]'))return;
    box.hidden=false;box.querySelector('button').focus();
  });
})();

/* the clicked card's photo takes the "hero" name, so it morphs into the next page's photo head */
(function(){
  var link,named=[];
  function name(el,v){el.style.viewTransitionName=v;named.push(el)}
  addEventListener('click',function(e){link=e.target.closest('a')},true);
  addEventListener('pageswap',function(e){
    var img=link&&link.querySelector('img');
    if(!e.viewTransition||!img||!e.activation||link.href!==e.activation.entry.url)return;
    var head=document.querySelector('.cat-hero');
    if(head)name(head,'none'); // two elements with one name would cancel the transition
    name(img,'hero');
  });
  addEventListener('pageshow',function(){named.forEach(function(el){el.style.viewTransitionName=''});named=[];link=null}); // back button restores the old page
})();
