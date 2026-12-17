/* NOVAX9 shared site script: EN/VI i18n, mobile nav, year, icons.
   Each page defines window.I18N = { en:{...}, vi:{...} } before loading this file. */
(function(){
  // Shared footer strings, so every page's footer stays identical.
  // A page's own window.I18N overrides these if it defines the same key.
  var FOOT = {
    en:{ "foot-explore":"Explore", "foot-project":"Project", "foot-connect":"Community", "nav-gallery":"Gallery", "nav-guide":"Guide", "promo-cta":"Open Fotollection", "nav-convert":"LUT converter",
         "foot-based":"Inspired by NOVA by frxncyyy. GPLv3, free and never sold." },
    vi:{ "foot-explore":"Khám phá", "foot-project":"Dự án", "foot-connect":"Cộng đồng", "nav-gallery":"Thư viện ảnh", "nav-guide":"Hướng dẫn", "promo-cta":"Mở Fotollection", "nav-convert":"Chuyển đổi LUT",
         "foot-based":"Lấy cảm hứng từ NOVA của frxncyyy. GPLv3, miễn phí, không bán." }
  };
  function setLang(l){
    document.documentElement.lang = l;
    var en = document.getElementById('en'), vi = document.getElementById('vi');
    if(en){ en.classList.toggle('on', l==='en'); en.setAttribute('aria-pressed', l==='en'?'true':'false'); }
    if(vi){ vi.classList.toggle('on', l==='vi'); vi.setAttribute('aria-pressed', l==='vi'?'true':'false'); }
    var d = Object.assign({}, FOOT[l] || {}, (window.I18N && window.I18N[l]) || {});
    document.querySelectorAll('[data-i]').forEach(function(el){
      var k = el.getAttribute('data-i');
      if(d[k]!==undefined){
        if(typeof d[k]==='string' && d[k].indexOf('<')>=0) el.innerHTML = d[k];
        else el.textContent = d[k];
      }
    });
    try{ localStorage.setItem('novax9-lang', l); }catch(e){}
    if(window.lucide) lucide.createIcons(); // a translation may bring its own <i data-lucide>
  }
  window.setLang = setLang;

  // mobile nav toggle
  var ham = document.querySelector('.hamburger');
  var nav = document.getElementById('nav');
  if(ham && nav){
    ham.addEventListener('click', function(){
      var open = nav.classList.toggle('open');
      ham.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    // close the menu after tapping a link
    nav.querySelectorAll('a').forEach(function(a){
      a.addEventListener('click', function(){
        nav.classList.remove('open');
        ham.setAttribute('aria-expanded','false');
      });
    });
  }

  var yr = document.getElementById('yr');
  if(yr) yr.textContent = new Date().getFullYear();

  (function(){
    var l; try{ l = localStorage.getItem('novax9-lang'); }catch(e){}
    if(!l) l = (navigator.language||'en').toLowerCase().indexOf('vi')===0 ? 'vi' : 'en';
    setLang(l);
  })();

  // OS tabs (install guide): switch the Windows / macOS / Linux panel
  function setOS(os){
    document.querySelectorAll('.ostab-btn').forEach(function(b){ var on=b.dataset.os===os; b.classList.toggle('active', on); b.setAttribute('aria-selected', on?'true':'false'); });
    document.querySelectorAll('.ostab-panel').forEach(function(p){ p.classList.toggle('hidden', p.dataset.os!==os); });
    try{ localStorage.setItem('novax9-os', os); }catch(e){}
  }
  window.setOS = setOS;
  if(document.querySelector('.ostabs')){
    var os; try{ os = localStorage.getItem('novax9-os'); }catch(e){}
    if(!os){
      var p = (navigator.platform||navigator.userAgent||'').toLowerCase();
      os = p.indexOf('win')>=0 ? 'win'
         : (p.indexOf('mac')>=0 || p.indexOf('iphone')>=0 || p.indexOf('ipad')>=0) ? 'mac'
         : 'lin';
    }
    setOS(os);
  }

  // back-to-top button (created once; shows after scrolling, bottom-right)
  var toTop = document.createElement('button');
  toTop.className = 'to-top'; toTop.type = 'button';
  toTop.setAttribute('aria-label','Back to top');
  toTop.innerHTML = '<i data-lucide="arrow-up"></i>';
  toTop.addEventListener('click', function(){ window.scrollTo({ top:0, behavior:'smooth' }); });
  document.body.appendChild(toTop);
  (function(){ function onScroll(){ toTop.classList.toggle('show', (window.scrollY||document.documentElement.scrollTop) > 400); }
    window.addEventListener('scroll', onScroll, { passive:true }); onScroll(); })();

  if(window.lucide) lucide.createIcons();
})();
