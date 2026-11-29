/* reviews: one at a time, changes every 7 s; pauses on hover or focus; dots and arrows pick one. No auto-change for reduced motion. */
(function(){
  var box=document.getElementById('reviews');if(!box)return;
  var slides=[].slice.call(box.querySelectorAll('.qslide')),dots=[].slice.call(box.querySelectorAll('.qdots button')),i=0,timer=null,paused=false;
  if(slides.length<2)return;
  box.setAttribute('data-ready','');
  function show(n){i=(n+slides.length)%slides.length;slides.forEach(function(s,k){s.classList.toggle('on',k===i);if(k===i)s.removeAttribute('aria-hidden');else s.setAttribute('aria-hidden','true')});dots.forEach(function(d,k){d.setAttribute('aria-pressed',k===i?'true':'false')})}
  function pick(n){clearInterval(timer);show(n)} // once the visitor picks a quote, auto-change stops for good (WCAG 2.2.2, also on touch)
  dots.forEach(function(d,k){d.addEventListener('click',function(){pick(k)})});
  var pv=box.querySelector('.qprev'),nx=box.querySelector('.qnext');
  if(pv)pv.addEventListener('click',function(){pick(i-1)});
  if(nx)nx.addEventListener('click',function(){pick(i+1)});
  show(0);  // sets aria-hidden on the quotes not shown (the markup leaves them readable without the script)
  if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;
  var off=false;if(window.IntersectionObserver)new IntersectionObserver(function(es){off=!es[0].isIntersecting}).observe(box); // no changes while scrolled away
  box.addEventListener('mouseenter',function(){paused=true});box.addEventListener('mouseleave',function(){paused=false});
  box.addEventListener('focusin',function(){paused=true});box.addEventListener('focusout',function(){paused=false});
  timer=setInterval(function(){if(!paused&&!off&&!document.hidden)show(i+1)},7000);
})();

/* partner marquee: paused while off screen (saves battery on phones) */
(function(){
  var m=document.querySelector('.marquee');if(!m||!window.IntersectionObserver)return;
  new IntersectionObserver(function(es){m.classList.toggle('off',!es[0].isIntersecting)}).observe(m);
})();

/* MOTION: reveal on scroll. Off for prefers-reduced-motion. */
(function(){
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,io=window.IntersectionObserver;
  if(reduce||!io)return;
  document.documentElement.classList.add('js');

  /* 1. reveal: elements rise and fade in once, neighbours in a row follow 70ms apart */
  var rv=[].slice.call(document.querySelectorAll('.rv'));
  var seen=new IntersectionObserver(function(es){
    es.forEach(function(e){
      if(!e.isIntersecting)return;
      var el=e.target,sib=[].slice.call(el.parentNode.children).filter(function(x){return x.classList.contains('rv')});
      el.style.transitionDelay=Math.min(sib.indexOf(el),4)*70+'ms';
      el.classList.add('in');seen.unobserve(el);
      /* once shown, hand the element back to its own styles so hover effects and transitions work as written */
      setTimeout(function(){el.classList.remove('rv','in');el.style.transitionDelay=''},1100+Math.min(sib.indexOf(el),4)*70);
    });
  },{threshold:0}); // starts as soon as the first pixel enters
  rv.forEach(function(el){seen.observe(el)});
})(); // figures count up in site.js (shared with the About page)
