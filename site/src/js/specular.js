/* Specular rim light on secondary buttons (.btn-glass) and the header's glass pills (.logo, .pill, .nav-l): the bright spot sits on the button edge nearest the pointer and fades with distance
   (full strength at the button, idle strength 0.35 beyond 250px). Skipped on touch and with reduced motion. */
(function(){
  if(window.matchMedia('(prefers-reduced-motion: reduce)').matches||window.matchMedia('(hover: none)').matches)return;
  var P=250,IDLE=.35,px=null,py=null,raf=0;
  function frame(){
    raf=0;
    [].forEach.call(document.querySelectorAll('.btn-glass,.logo,.pill,.nav-l'),function(b){
      if(px===null){b.style.removeProperty('--mx');b.style.removeProperty('--my');b.style.removeProperty('--si');return}
      var r=b.getBoundingClientRect();
      if(r.bottom<-P||r.top>window.innerHeight+P)return;
      var cx=Math.max(r.left,Math.min(px,r.right)),cy=Math.max(r.top,Math.min(py,r.bottom));
      var k=Math.max(0,1-Math.hypot(px-cx,py-cy)/P);
      b.style.setProperty('--mx',(cx-r.left)+'px');
      b.style.setProperty('--my',(cy-r.top)+'px');
      b.style.setProperty('--si',(IDLE+(1-IDLE)*k).toFixed(3));
    });
  }
  function queue(){if(!raf)raf=requestAnimationFrame(frame)}
  window.addEventListener('pointermove',function(e){px=e.clientX;py=e.clientY;queue()},{passive:true});
  window.addEventListener('scroll',function(){if(px!==null)queue()},{passive:true});
  document.documentElement.addEventListener('mouseleave',function(){px=null;py=null;queue()});
})();
