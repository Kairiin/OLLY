/* Scrolling rows (works on home and About, news on home): prev/next buttons, a progress bar that shows how much is left
   to see, and drag-to-scroll with the mouse. One entry per row: [row id, prev id, next id, item selector]. */
(function(){
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  [['nrow','nprev','nnext','.ncard'],['wrow','wprev','wnext','.wpair']].forEach(function(c){
    var row=document.getElementById(c[0]),prev=document.getElementById(c[1]),next=document.getElementById(c[2]),item=row&&row.querySelector(c[3]);
    if(!item)return;
    var bar=row.nextElementSibling&&row.nextElementSibling.classList.contains('rbar')?row.nextElementSibling.firstElementChild:null;
    function step(){return item.getBoundingClientRect().width+(parseFloat(getComputedStyle(row).columnGap)||0)}
    function go(d){row.scrollBy({left:d*step(),behavior:reduce?'auto':'smooth'})}
    function upd(){
      var max=row.scrollWidth-row.clientWidth;
      if(prev)prev.disabled=row.scrollLeft<4;
      if(next)next.disabled=row.scrollLeft>=max-4;
      if(bar){var w=row.clientWidth/row.scrollWidth;bar.style.width=w*100+'%';bar.style.transform='translateX('+(max>0?row.scrollLeft/max*(1/w-1)*100:0)+'%)'}
    }
    if(prev)prev.addEventListener('click',function(){go(-1)});
    if(next)next.addEventListener('click',function(){go(1)});
    row.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);upd();
    /* mouse drag: snapping is off while dragging so the row follows the pointer, then it settles on the nearest item */
    var x0=0,s0=0,down=false,moved=false;
    row.addEventListener('pointerdown',function(e){if(e.pointerType!=='mouse'||e.button)return;down=true;moved=false;x0=e.clientX;s0=row.scrollLeft});
    row.addEventListener('pointermove',function(e){
      if(!down)return;
      if(!moved&&Math.abs(e.clientX-x0)>5){moved=true;row.classList.add('drag');row.setPointerCapture(e.pointerId)}
      if(moved)row.scrollLeft=s0-(e.clientX-x0);
    });
    function up(){if(!down)return;down=false;row.classList.remove('drag')}
    row.addEventListener('pointerup',up);row.addEventListener('pointercancel',up);
    row.addEventListener('click',function(e){if(moved){e.preventDefault();e.stopPropagation();moved=false}},true);
    row.addEventListener('dragstart',function(e){e.preventDefault()});
  });
})();
