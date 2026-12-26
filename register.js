/* Keep installation and offline status separate from financial data. */
if ('serviceWorker' in navigator && window.isSecureContext) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/pwa-sw.js', {scope:'/'})
      .catch(error => console.warn('ONTERA: PWA não registrado:', error.name));
  });
}
window.addEventListener('DOMContentLoaded', () => {
  const banner = document.createElement('div');
  banner.setAttribute('role', 'status');
  banner.setAttribute('aria-live', 'polite');
  banner.textContent = 'SEM CONEXÃO • Confira no sistema se a última operação foi registrada antes de tentar novamente.';
  Object.assign(banner.style, {
    position:'fixed',bottom:'max(12px, env(safe-area-inset-bottom))',
    left:'12px',right:'12px',zIndex:'100000',background:'#983d25',color:'#fff',
    padding:'12px 16px',borderRadius:'10px',boxShadow:'0 4px 14px #0003',
    font:'600 13px/1.45 sans-serif',textAlign:'center',pointerEvents:'none'
  });
  document.body.appendChild(banner);
  function update(){ banner.style.display = navigator.onLine ? 'none' : 'block'; }
  window.addEventListener('online',update);
  window.addEventListener('offline',update);
  update();
});
