/* NOVAX9 shared site script: language menu, mobile nav, year, icons.
   Pages are built per language by tools/build-site.py; window.I18N holds this page's strings for scripts. */
(function(){
  // The page is already in its language (tools/build-site.py renders one copy per language); scripts that draw text
  // read window.I18N[NOVA_LANG], with English as the fallback.
  var LANG = document.documentElement.getAttribute('data-lang') || 'en';
  window.NOVA_LANG = LANG;
  var D = (window.I18N && window.I18N[LANG]) || {};

  // The language menu (Fotollection's): opens under its button; a pick is remembered for the first-visit redirect.
  var langMenu = document.getElementById('lang-menu');
  if(langMenu){
    langMenu.addEventListener('beforetoggle', function(e){
      if(e.newState !== 'open') return;
      var b = document.querySelector('[popovertarget="lang-menu"]'); if(!b) return;
      var r = b.getBoundingClientRect();
      langMenu.style.top = (r.bottom + 8) + 'px';
      langMenu.style.right = Math.max(16, innerWidth - r.right) + 'px';
    });
    langMenu.addEventListener('click', function(e){
      var a = e.target.closest('a[data-lang]');
      if(a) try{ localStorage.setItem('novax9-lang', a.getAttribute('data-lang')); }catch(err){}
    });
  }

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
  toTop.setAttribute('aria-label', D['to-top'] || 'Back to top');
  toTop.innerHTML = '<i data-lucide="arrow-up"></i>';
  toTop.addEventListener('click', function(){ window.scrollTo({ top:0, behavior:'smooth' }); });
  document.body.appendChild(toTop);
  (function(){ function onScroll(){ toTop.classList.toggle('show', (window.scrollY||document.documentElement.scrollTop) > 400); }
    window.addEventListener('scroll', onScroll, { passive:true }); onScroll(); })();

  if(window.lucide) lucide.createIcons();
})();
