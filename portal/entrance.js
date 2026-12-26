// Run before the header is painted. Direct links and in-site navigation skip the welcome screen.
(() => {
 const screen = document.querySelector('.entrance')
 if (!screen.showModal || location.hash || document.referrer.startsWith(location.origin + '/')) return
 const key = 'molight.entered'
 try {
  if (sessionStorage.getItem(key)) return
 } catch { /* Browsing without storage still supports entering the site. */ }

 screen.addEventListener('close', () => {
  try { sessionStorage.setItem(key, '1') } catch {}
  document.querySelector('.brand')?.focus({preventScroll: true})
 })
 screen.querySelector('.entrance-copy').addEventListener('click', () => {
  if (screen.animate && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
   const fade = screen.animate([{opacity: 1}, {opacity: 0}], {duration: 320, easing: 'ease-in-out', fill: 'forwards'})
   fade.onfinish = fade.oncancel = () => screen.close()
  } else screen.close()
 }, {once: true})
 screen.showModal()
})()
