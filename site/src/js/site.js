/* Every page: count-up figures, product gallery, news filter, quote form. Nav lives in nav.js. */
(function(){
  /* Google Analytics events (only when the page loads GA, see build.py GA_ID) */
  function track(n,p){if(window.gtag)window.gtag('event',n,p||{})}  // phone, email and quote-button clicks are tracked in nav.js (every page)
  var calm=matchMedia('(prefers-reduced-motion: reduce)').matches; // one reduced-motion check for every effect below
  /* inner pages: blocks below the first screen rise in once as they enter it (landing page does this in home.js) */
  var blocks=[].slice.call(document.querySelectorAll('main.page>section.blk'));
  if(blocks.length&&window.IntersectionObserver&&!calm){
    document.documentElement.classList.add('js');
    var io=new IntersectionObserver(function(es){es.forEach(function(e){
      if(!e.isIntersecting)return;
      var el=e.target;el.classList.add('in');io.unobserve(el);
      setTimeout(function(){el.classList.remove('rv','in')},900);
    })},{threshold:0}); // starts as soon as the first pixel enters
    blocks.forEach(function(el){if(el.getBoundingClientRect().top<innerHeight)return;el.classList.add('rv');io.observe(el)}); // the first screen is never hidden
  }
  /* product gallery: arrows or thumbnails swap the main picture; dots show where you are */
  function initGallery(v){
    var main=v.querySelector('.vmain img'); if(!main)return;
    var thumbs=[].slice.call(v.querySelectorAll('.thumb')),cap=v.querySelector('.vcap'),pos=v.querySelector('.vpos'),cur=0;
    function show(n){
      cur=(n+thumbs.length)%thumbs.length;var b=thumbs[cur];
      main.src=b.dataset.src;var s=main.previousElementSibling;if(s&&s.tagName==='SOURCE'){s.srcset=b.dataset.src.replace(/\.(jpg|png)$/,'.webp');s.removeAttribute('sizes')}main.alt=b.dataset.alt;if(cap)cap.textContent=b.dataset.cap||'';
      if(pos)[].forEach.call(pos.children,function(d,i){d.classList.toggle('on',i===cur)});
      thumbs.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
      b.scrollIntoView({block:'nearest',inline:'nearest'});
    }
    thumbs.forEach(function(b,i){b.addEventListener('click',function(){show(i)})});
    [].forEach.call(v.querySelectorAll('.vnav'),function(b){
      b.addEventListener('click',function(){show(cur+(b.classList.contains('next')?1:-1))});
    });
  }
  document.querySelectorAll('.variant').forEach(initGallery);

  var XICON='<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>';
  /* variant cards: "Loe rohkem" opens the details in a panel under the card's row. The card stays where it is and no other card moves. */
  var vcards=[].slice.call(document.querySelectorAll('.variants.rows .variant')),
      vpanel=document.createElement('section'),vopen=null;
  vpanel.className='vpanel';vpanel.id='vpanel';vpanel.hidden=true;
  function rowEnd(v){ // last card in the same grid row as v
    var end=v;for(var n=v.nextElementSibling;n;n=n.nextElementSibling){if(n===vpanel)continue;if(n.offsetTop!==v.offsetTop)break;end=n}return end;
  }
  function closeV(focus){
    if(!vopen)return;var v=vopen,b=v.querySelector('.vmore');
    var d=vpanel.querySelector('.vdet');d._kids.forEach(function(k){d.appendChild(k)}); // restore the source order
    v.querySelector('.vbody').insertBefore(d,b.parentNode);d.hidden=true;
    v.classList.remove('on');b.setAttribute('aria-expanded','false');b.textContent='Loe rohkem';
    vpanel.hidden=true;vpanel.innerHTML='';vopen=null;if(focus)b.focus();
  }
  function openV(v){
    closeV(false);vopen=v;
    var gallery=v.querySelector('.vgal'),h=v.querySelector('h3'),d=v.querySelector('.vdet'),b=v.querySelector('.vmore');
    vpanel.setAttribute('aria-label',h?h.textContent:'Variandi andmed');
    vpanel.innerHTML='<div class="vp-head"><h3 tabindex="-1"></h3><button type="button" class="vp-close btn btn-tone"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>Sulge</button></div><div class="vp-media"></div><div class="vp-info"></div>';
    var m=vpanel.querySelector('.vp-media');
    if(gallery){var c=gallery.cloneNode(true);m.appendChild(c);initGallery(c)}
    vpanel.querySelector('h3').textContent=h?h.textContent:'';
    // balance the two columns: benefits under the pictures; technical data, colours and the quote button on the right
    d._kids=[].slice.call(d.children);
    d._kids.forEach(function(k){if(k.matches('.perks-h,.perks'))m.appendChild(k)});
    d.hidden=false;vpanel.querySelector('.vp-info').appendChild(d);
    vpanel.querySelector('.vp-close').addEventListener('click',function(){closeV(true)});
    v.classList.add('on');b.setAttribute('aria-expanded','true');b.innerHTML=XICON+'Sulge';
    rowEnd(v).after(vpanel);vpanel.hidden=false;
    var r=vpanel.getBoundingClientRect();
    if(r.top>innerHeight*.6)window.scrollBy({top:r.top-innerHeight*.3,behavior:calm?'auto':'smooth'});
    vpanel.querySelector('h3').focus({preventScroll:true});
  }
  vcards.forEach(function(v){
    var b=v.querySelector('.vmore');if(!b)return;
    v.querySelector('.vdet').hidden=true;b.setAttribute('aria-controls','vpanel');
    b.addEventListener('click',function(e){e.stopPropagation();vopen===v?closeV(true):openV(v)});
    v.addEventListener('click',function(e){if(!e.target.closest('a,button'))b.click()}); // the whole card opens it
  });
  if(vcards.length){
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&vopen&&vpanel.contains(document.activeElement))closeV(true)});
    var rz;window.addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){if(vopen)rowEnd(vopen).after(vpanel)},150)});
  }

  /* product variants: filter by group (names are few and specific, so no search) */
  var gbar=document.getElementById('vgroups');
  if(gbar){
    var vgroups=[].slice.call(document.querySelectorAll('.vgroup')),cnt=document.getElementById('vcount');
    [].forEach.call(gbar.querySelectorAll('button'),function(b){
      b.addEventListener('click',function(){
        var n=0;
        [].forEach.call(gbar.querySelectorAll('button'),function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
        vgroups.forEach(function(g){g.hidden=b.dataset.g!=='*'&&g.dataset.g!==b.dataset.g;if(!g.hidden)n+=g.querySelectorAll('.variant').length});
        cnt.textContent=n+' varianti valikus';
      });
    });
  }

  /* comparison dialog: opens from its button, closes with the cross, Escape or a click outside */
  [].forEach.call(document.querySelectorAll('[data-dialog]'),function(b){
    var dl=document.getElementById(b.dataset.dialog);if(!dl||!dl.showModal)return;
    b.addEventListener('click',function(){dl.showModal()});
    dl.querySelector('.cmp-close').addEventListener('click',function(){dl.close()});
    dl.addEventListener('click',function(e){if(e.target===dl)dl.close()});
    dl.addEventListener('close',function(){b.focus()});
    /* rows: drag by the grip or remove from the comparison; "Taasta kõik read" brings removed ones back */
    var tb=dl.querySelector('tbody'),reset=dl.querySelector('.cmp-reset');if(!tb)return;
    function sib(r,d){do{r=d<0?r.previousElementSibling:r.nextElementSibling}while(r&&r.hidden);return r}
    var live=document.createElement('p');live.className='sr';live.setAttribute('aria-live','polite');dl.appendChild(live);
    function shown(){return [].filter.call(tb.rows,function(r){return !r.hidden})}
    function say(r){var v=shown();live.textContent=r.querySelector('.cmp-row span').textContent+': '+(v.indexOf(r)+1)+'. rida '+v.length+'-st'}
    tb.addEventListener('click',function(e){
      var c=e.target.closest('[data-act=del]');if(!c)return;
      var r=c.closest('tr'),n=sib(r,1)||sib(r,-1);r.hidden=true;tb.appendChild(r);reset.hidden=false;
      (n?n.querySelector('[data-act=del]'):reset).focus();
    });
    /* grip: drag a row up or down; with the keyboard the arrow keys move it */
    tb.addEventListener('keydown',function(e){
      var grip=e.target.closest('.cmp-grip');if(!grip||(e.key!=='ArrowUp'&&e.key!=='ArrowDown'))return;
      e.preventDefault();var r=grip.closest('tr'),up=e.key==='ArrowUp',s=sib(r,up?-1:1);if(!s)return;
      tb.insertBefore(r,up?s:s.nextElementSibling);grip.focus();say(r);
    });
    tb.addEventListener('pointerdown',function(e){
      var grip=e.target.closest('.cmp-grip');if(!grip||e.button>0)return;
      e.preventDefault();var r=grip.closest('tr');r.classList.add('drag'); // listen on the document: moving the row in the DOM would drop pointer capture
      function move(ev){
        var after=null;shown().some(function(x){if(x===r)return false;var b=x.getBoundingClientRect();if(ev.clientY<b.top+b.height/2){after=x;return true}});
        var end=after||[].filter.call(tb.rows,function(x){return x.hidden})[0]||null;
        if(end!==r.nextElementSibling&&end!==r)tb.insertBefore(r,end);
      }
      function up(){document.removeEventListener('pointermove',move);document.removeEventListener('pointerup',up);document.removeEventListener('pointercancel',up);r.classList.remove('drag');grip.focus();say(r)}
      document.addEventListener('pointermove',move);document.addEventListener('pointerup',up);document.addEventListener('pointercancel',up);
    });
    /* "Küsi pakkumist nende kohta": the rows still in the table go to the form */
    var ask=dl.querySelector('.cmp-ask');
    if(ask)ask.addEventListener('click',function(){
      var names=shown().map(function(r){return r.querySelector('.cmp-row span').textContent});
      var u=new URL(ask.href);u.searchParams.set('toode',names.join('|'));ask.href=u.toString();
    });
    reset.addEventListener('click',function(){
      [].forEach.call(tb.rows,function(r){r.hidden=false});reset.hidden=true;tb.querySelector('[data-act=del]').focus();
    });
  });

  /* news: filter by tag */
  var bar=document.getElementById('filters');
  if(bar){
    var cards=[].slice.call(document.querySelectorAll('.ngrid [data-tag]')),btns=[].slice.call(bar.querySelectorAll('button'));
    btns.forEach(function(b){
      b.addEventListener('click',function(){
        btns.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
        cards.forEach(function(c){c.hidden=b.dataset.tag!=='*'&&c.dataset.tag!==b.dataset.tag});
      });
    });
  }

  /* section filters (documents, products): chips show one section; the line under them says what is shown, so the change is visible even when that section is already first */
  [].forEach.call(document.querySelectorAll('.secfilters'),function(dbar){
    var dbtns=[].slice.call(dbar.querySelectorAll('button')),
        secs=dbtns.map(function(x){return document.getElementById(x.dataset.sec)}).filter(Boolean),
        st=dbar.parentNode.querySelector('.fstat');
    var pick=function(id,scroll){
      var on=null;
      dbtns.forEach(function(x){x.setAttribute('aria-pressed',x.dataset.sec===id?'true':'false');if(x.dataset.sec===id)on=x});
      secs.forEach(function(s){s.hidden=id!=='*'&&s.id!==id});
      if(st&&on)st.textContent=id==='*'?st.dataset.all:on.firstChild.nodeValue.trim()+': '+on.querySelector('span').textContent+' '+st.dataset.unit;
      if(scroll&&id!=='*'){var t=document.getElementById(id);if(t&&t.getBoundingClientRect().top>innerHeight*.6)t.scrollIntoView({behavior:calm?'auto':'smooth'})}
    };
    dbtns.forEach(function(b){b.addEventListener('click',function(){pick(b.dataset.sec,true)})});
    var h=location.hash.slice(1);
    if(h&&dbtns.some(function(x){return x.dataset.sec===h}))pick(h,false);
  });

  /* figures count up from zero once in view (same as the landing page) */
  var nums=[];
  [].forEach.call(document.querySelectorAll('.stat b'),function(b){
    var t=b.firstChild;if(!t||t.nodeType!==3)return;
    var m=t.nodeValue.match(/^(\d+(?:[\s\u00a0]\d{3})*)/);if(!m)return;
    var sr=document.createElement('span'),w=document.createElement('span');sr.className='sr';sr.textContent=t.nodeValue;w.setAttribute('aria-hidden','true');b.insertBefore(sr,t);b.insertBefore(w,t);w.appendChild(t); // screen readers read the final figure
    nums.push({b:b,t:t,end:parseInt(m[1].replace(/\D/g,''),10),tail:t.nodeValue.slice(m[1].length),w:b.getBoundingClientRect().width});
  });
  if(nums.length&&window.IntersectionObserver&&!calm){
    var dur=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--dur-count'))*1000||1200,fmt=function(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0')};
    var cio=new IntersectionObserver(function(es){es.forEach(function(e){
      if(!e.isIntersecting)return;cio.unobserve(e.target);
      var o=nums.filter(function(x){return x.b===e.target})[0],t0=performance.now();
      o.b.style.minWidth=o.w+'px';o.b.style.fontVariantNumeric='tabular-nums';
      (function step(now){var p=Math.min((now-t0)/dur,1);o.t.nodeValue=fmt(Math.round(o.end*(1-Math.pow(1-p,3))))+o.tail;if(p<1)requestAnimationFrame(step)})(t0);
    })},{threshold:.6});
    nums.forEach(function(o){o.t.nodeValue=fmt(0)+o.tail;cio.observe(o.b)});
  }

  /* info buttons: toggle the hint below the label; Escape or a click elsewhere closes it */
  var infos=[].slice.call(document.querySelectorAll('.info'));
  function closeInfos(except){infos.forEach(function(b){if(b===except)return;b._pin=false;b.setAttribute('aria-expanded','false');var t=document.getElementById(b.getAttribute('aria-controls'));if(t)t.hidden=true})}
  infos.forEach(function(b){
    b.addEventListener('click',function(e){
      e.stopPropagation();
      var t=document.getElementById(b.getAttribute('aria-controls')),open=b.getAttribute('aria-expanded')!=='true';
      if(b._hov&&!b._pin){b._pin=true;return} // opened by hover: the click keeps it open
      b._pin=open;closeInfos(b);b.setAttribute('aria-expanded',open?'true':'false');if(t)t.hidden=!open;
    });
    if(matchMedia('(hover:hover)').matches){ // with a mouse the note opens on hover
      var set=function(open){var t=document.getElementById(b.getAttribute('aria-controls'));if(open)closeInfos(b);b.setAttribute('aria-expanded',open?'true':'false');if(t)t.hidden=!open};
      b.addEventListener('mouseenter',function(){b._hov=true;set(true)});
      b.addEventListener('mouseleave',function(){b._hov=false;if(!b._pin)set(false)});
    }
  });
  document.addEventListener('click',function(e){if(!e.target.closest('.tip'))closeInfos()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')closeInfos()});

  /* quote form: no backend here, so it opens the visitor's mail app with the details filled in */
  var f=document.getElementById('quoteForm');
  if(f){
    var MSG={name:'Palun sisesta oma nimi.',email:'Palun sisesta e-posti aadress.',service:'Vali vähemalt üks. Kui pole kindel, vali „Muu“.'};
    var BAD_EMAIL='See e-posti aadress ei tundu õige. Näide: nimi@firma.ee.';
    var show=function(el,text){
      var er=document.getElementById('err-'+el.id);
      el.setAttribute('aria-invalid',text?'true':'false');
      if(er){er.textContent=text||'';er.hidden=!text}
    };
    var check=function(el){
      var v=(el.value||'').trim(),text='';
      if(el.required&&!v)text=MSG[el.id];
      else if(el.type==='email'&&v&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v))text=BAD_EMAIL;
      show(el,text);return !text;
    };
    var req=[].slice.call(f.querySelectorAll('[required]'));
    req.forEach(function(el){
      el.addEventListener('blur',function(){if(el.value.trim()||el.getAttribute('aria-invalid')==='true')check(el)});
      el.addEventListener('input',function(){if(el.getAttribute('aria-invalid')==='true')check(el);document.getElementById('formErr').hidden=!req.concat(document.getElementById('service')).some(function(x){return x.getAttribute('aria-invalid')==='true'})});
    });
    /* the chosen service sets the message hint; roof profiles also show profile, coating, colour and area */
    var svc=document.getElementById('service'),boxes=[].slice.call(svc.querySelectorAll('input')),roof=document.getElementById('roofFields'),det=document.getElementById('roofDetails'),hint=document.getElementById('msgHint'),msg=document.getElementById('message'),hint0=hint.textContent;
    var picked=function(){return boxes.filter(function(b){return b.checked})};
    var checkSvc=function(){var text=picked().length?'':MSG.service;show(svc,text);return !text};
    var known=[].slice.call(f.querySelectorAll('[name=known]'));
    var onKnown=function(){var yes=known[1].checked;det.hidden=!yes;det.disabled=!yes};
    known.forEach(function(r){r.addEventListener('change',onKnown)});
    /* AZ is unpainted alutsink: no colour to choose, so the colour field steps aside */
    var coat=document.getElementById('coating'),col=document.getElementById('colour'),colFld=col.closest('.fld');
    var isAZ=function(){return /^AZ/.test(coat.value)};
    coat.addEventListener('change',function(){var az=isAZ();colFld.hidden=az;col.disabled=az;if(az)col.value=''});
    var onService=function(){
      var on=picked(),isRoof=on.some(function(b){return b.dataset.cat===roof.dataset.cat});
      hint.textContent=on.length===1?on[0].dataset.hint:on.length>1?'Kirjelda lühidalt iga valitud asja kohta: mõõdud, kogused ja mida veel vajad.':hint0;
      roof.hidden=!isRoof;roof.disabled=!isRoof;
      if(svc.getAttribute('aria-invalid')==='true'){checkSvc();document.getElementById('formErr').hidden=!req.concat(svc).some(function(x){return x.getAttribute('aria-invalid')==='true'})}
    };
    svc.addEventListener('change',onService);
    /* links from product pages carry the category (teenus) and chosen variants (toode, separated by |) */
    var q=new URLSearchParams(location.search),cat=q.get('teenus'),items=(q.get('toode')||'').split('|').filter(Boolean);
    if(cat)boxes.forEach(function(b){if(b.dataset.cat===cat)b.checked=true});
    onService();
    if(items.length){
      var pf=document.getElementById('profile'),hit=items.length===1&&[].some.call(pf.options,function(o){return o.value===items[0]});
      if(hit&&!roof.disabled){known[1].checked=true;onKnown();pf.value=items[0]}
      else if(!msg.value)msg.value=(items.length>1?'Võrdlesin neid variante: ':'Huvi pakub: ')+items.join(', ')+'\n\n';
    }
    /* started vs sent shows how many leave the form half-way; own name so GA4's automatic form_start is not counted twice */
    var started=function(){track('quote_form_start');f.removeEventListener('input',started)};
    f.addEventListener('input',started);
    var prod=items.join(' | ');
    var ENDPOINT=f.dataset.endpoint||'',fileField=document.getElementById('fileField'),okBox=f.querySelector('.form-ok'),fe=document.getElementById('formErr');
    if(ENDPOINT&&fileField)fileField.hidden=false;
    var OK_T='Päring jõudis meieni',OK_P='Aitäh! Vaatame sinu päringu üle ja vastame järgmiseks tööpäevaks.';
    var done=function(title,text){okBox.querySelector('h2').textContent=title;okBox.querySelector('p').textContent=text;f.classList.add('sent');okBox.scrollIntoView({block:'nearest'})};
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var bad=req.filter(function(el){return !check(el)});
      if(!checkSvc())bad.push(boxes[0]);
      fe.textContent='Mõni väli vajab täitmist. Kontrolli märgitud välju.';
      fe.hidden=bad.length===0;
      if(bad.length){bad[0].focus();return}
      if(ENDPOINT){
        /* bots: the hidden field filled in, or sent within 3 s of opening the page, gets a thank-you but is not sent */
        if(f.elements._gotcha.value||performance.now()<3000){done(OK_T,OK_P);return}
        /* real sending: confirmation only after the server accepted the request */
        var btn=f.querySelector('[type=submit]'),d0=new FormData(f).getAll('service').join(', ');btn.disabled=true;
        fetch(ENDPOINT,{method:'POST',body:new FormData(f)}).then(function(r){
          if(!r.ok)throw new Error('http '+r.status);
          done(OK_T,OK_P);track('generate_lead',{method:'form',service:d0,product:prod});
        }).catch(function(){
          fe.textContent='Päringu saatmine ei õnnestunud. Proovi uuesti või kirjuta aadressile olly@olly.ee.';fe.hidden=false;btn.disabled=false;
        });
        return;
      }
      if(f.dataset.demo){
        /* preview build without a server: behave like a successful send so the flow can be tried (nothing leaves the browser) */
        var db=f.querySelector('[type=submit]');db.disabled=true;
        setTimeout(function(){done(OK_T,OK_P);track('generate_lead',{method:'demo',service:new FormData(f).getAll('service').join(', '),product:prod})},700);
        return;
      }
      /* production without a server: open the visitor's mail app with the details filled in */
      var d=new FormData(f),g=function(k){return (d.get(k)||'').toString().trim()};
      // a number typed with its own + or 00 prefix wins over the chosen country code
      var phone=function(){var n=g('phone');return !n?'':/^(\+|00)/.test(n)?n:(g('phone_cc')+' '+n).trim()};
      var lines=['Nimi: '+g('name'),'E-post: '+g('email'),'Telefon: '+phone(),'Asukoht: '+g('city'),'Teenus: '+d.getAll('service').join(', ')];
      if(!roof.disabled){
        if(det.disabled)lines.push('Katuse andmed: ei tea veel, vajan nõu');
        else lines.push('Profiil: '+(g('profile')||'valimata'),'Pinnakate: '+(g('coating')||'valimata'),'Värvitoon: '+(isAZ()?'värvimata':g('colour')||'valimata'),'Katuse pindala: '+(g('area')?g('area')+' m²':'teadmata'));
      }
      var subj=encodeURIComponent('Pakkumise päring: '+d.getAll('service').join(', ')),head=lines.concat(['','Sõnum:']).join('\n'),m=g('message');
      /* some mail apps (Outlook on Windows) open nothing when the link is longer than about 2000 characters: shorten the message to fit */
      var CUT='\n…(sõnum lühendatud, täpsusta vastuskirjas)',room=1900-subj.length-encodeURIComponent(head+'\n').length;
      if(encodeURIComponent(m).length>room){while(m&&encodeURIComponent(m+CUT).length>room)m=m.slice(0,-20).replace(/[\ud800-\udbff]$/,"");m+=CUT}  // never leave half an emoji: encodeURIComponent throws on it
      var body=head+'\n'+m;
      /* the mail app opening is not a sent request: own event name, so generate_lead counts only real sends */
      track('quote_mail_opened',{service:d.getAll('service').join(', '),product:prod});
      done('Päring on valmis','Proovisime avada sinu e-posti rakenduse valmis kirjaga. Kui midagi ei avanenud, kirjuta oma päring aadressile olly@olly.ee.');
      window.location.href='mailto:olly@olly.ee?subject='+subj+'&body='+encodeURIComponent(body);
    });
  }

})();

/* Works accordion (About page): one panel open at a time. Hover opens on mouse devices; tap, Enter or focus opens everywhere. */
(function(){
  document.querySelectorAll('.acc').forEach(function(acc){
    var items=[].slice.call(acc.querySelectorAll('.acc-i'));acc.setAttribute('data-ready','');  // closed captions hide only once this runs
    function open(it){
      items.forEach(function(x){var on=x===it;x.classList.toggle('on',on);x.querySelector('.acc-open').setAttribute('aria-expanded',on?'true':'false')});
    }
    var hover=window.matchMedia('(hover: hover)').matches;
    items.forEach(function(it){
      var b=it.querySelector('.acc-open');
      b.addEventListener('click',function(){open(it)});
      b.addEventListener('focus',function(){open(it)});
      if(hover)it.addEventListener('pointerenter',function(){open(it)});
    });
  });
})();

/* phones with no built-in PDF viewer (Android Chrome) download PDFs: "Vaata" opens our viewer page instead */
(function(){
  if(navigator.pdfViewerEnabled!==false)return;
  var css=document.querySelector('link[href*="assets/css/olly.css"]');if(!css)return;
  var viewer=css.href.replace(/assets\/css\/olly\.css.*/,'vaata.html');
  [].forEach.call(document.querySelectorAll('a.dbtn:not(.dl)[href$=".pdf"]'),function(a){
    var t=(a.getAttribute('aria-label')||'').replace(/^Vaata:\s*/,'').replace(/\s*\(PDF.*$/,'');
    a.href=viewer+'?f='+encodeURIComponent(a.href)+(t?'&t='+encodeURIComponent(t):'');
    a.removeAttribute('target');a.setAttribute('aria-label','Vaata: '+t);
  });
})();
