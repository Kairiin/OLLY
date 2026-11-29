/* PDF viewer for phones whose browser has no built-in one (Android Chrome downloads PDFs instead).
   Renders every page with PDF.js. Reads only Olly's own files: this site or meedia.olly.ee, which must send
   Access-Control-Allow-Origin for this site (see HANDOFF.md). If it cannot read the file, it offers the download. */
(function(){
  var q=new URLSearchParams(location.search),f=q.get('f')||'',t=q.get('t')||'',box=document.getElementById('pdfv'),st=document.getElementById('pdfStatus'),dl=document.getElementById('pdfDl');
  var u;try{u=new URL(f,location.href)}catch(e){}
  var ok=u&&/\.pdf$/i.test(u.pathname)&&(u.origin===location.origin||u.origin==='https://meedia.olly.ee');
  if(t)document.querySelector('#main h1').textContent=t;
  if(!ok){st.textContent='Dokumenti ei leitud.';dl.hidden=true;return}
  dl.href=u.href;
  function fail(){st.textContent='Dokumenti ei saanud siin avada. Lae see alla, telefon avab selle oma PDF-rakenduses.'}
  var s=document.createElement('script');
  s.src='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js';
  s.onerror=fail;
  s.onload=function(){
    var lib=window.pdfjsLib;lib.GlobalWorkerOptions.workerSrc='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
    lib.getDocument(u.href).promise.then(function(doc){
      st.textContent=doc.numPages+(doc.numPages===1?' lehekülg':' lehekülge');
      var w=box.clientWidth,dpr=Math.min(window.devicePixelRatio||1,2),chain=Promise.resolve();
      for(var i=1;i<=doc.numPages;i++)(function(n){
        chain=chain.then(function(){return doc.getPage(n)}).then(function(p){
          var v=p.getViewport({scale:w/p.getViewport({scale:1}).width*dpr}),c=document.createElement('canvas');
          c.width=v.width;c.height=v.height;c.setAttribute('aria-label','Lehekülg '+n);
          box.appendChild(c);return p.render({canvasContext:c.getContext('2d'),viewport:v}).promise;
        });
      })(i);
      chain.catch(fail);
    }).catch(fail);
  };
  document.head.appendChild(s);
})();
