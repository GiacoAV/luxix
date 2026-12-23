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
    // Place it under its button, kept inside the window: on a phone the button sits at the LEFT of the open nav and
    // low on the screen, so align to whichever edge fits and open upwards when there is no room below.
    function place(w, h){
      var b = document.querySelector('[popovertarget="lang-menu"]'); if(!b) return;
      var r = b.getBoundingClientRect();
      var left = Math.min(Math.max(16, r.right - w), innerWidth - w - 16);
      if(r.left >= 16 && r.left + w <= innerWidth - 16 && r.right - w < 16) left = r.left;
      var top = r.bottom + 8;
      if(top + h > innerHeight - 8) top = Math.max(8, r.top - h - 8);
      langMenu.style.left = Math.max(8, left) + 'px'; langMenu.style.right = 'auto'; langMenu.style.top = top + 'px';
    }
    // The size is only known once the popover is open (it is display:none before), and 'toggle' fires a frame later.
    // A guessed size drew the menu below a low phone button for one frame, then jumped ~475 px up (owner 2026-12-19:
    // "giat" on the phone). So: stay invisible until placed with the REAL size, and remember that size for next time.
    var size = null;
    langMenu.addEventListener('beforetoggle', function(e){
      if(e.newState !== 'open') return;
      if(size) place(size[0], size[1]); else langMenu.style.visibility = 'hidden';
    });
    langMenu.addEventListener('toggle', function(e){
      if(e.newState !== 'open') return;
      size = [langMenu.offsetWidth, langMenu.offsetHeight];
      place(size[0], size[1]); langMenu.style.visibility = '';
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

  // The NOVAX9 -> LUXIX notice (owner 2026-12-23; markup in assets/_footer.html): opens when a visitor arrives.
  // "Got it", Esc or a click outside hide it for this visit (sessionStorage), "Don't show again" for good (localStorage).
  var rn = document.getElementById('rename-note');
  if(rn && rn.showPopover){
    var rnNever = null, rnSeen = null;
    try{ rnNever = localStorage.getItem('luxix-rename'); rnSeen = sessionStorage.getItem('luxix-rename'); }catch(e){}
    if(!rnNever && !rnSeen){
      rn.addEventListener('toggle', function(e){
        if(e.newState === 'closed') try{ sessionStorage.setItem('luxix-rename', '1'); }catch(err){}
      });
      rn.addEventListener('click', function(e){
        var b = e.target.closest('[data-rn]'); if(!b) return;
        if(b.getAttribute('data-rn') === 'never') try{ localStorage.setItem('luxix-rename', '1'); }catch(err){}
        rn.hidePopover();
      });
      rn.showPopover();
    }
  }

  if(window.lucide) lucide.createIcons();
})();
