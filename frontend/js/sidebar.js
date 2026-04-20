/* ============================================================
   SHAREWAY — sidebar.js
   Script partagé pour la navigation responsive
   ============================================================ */

document.addEventListener('DOMContentLoaded', function () {
  const burger  = document.getElementById('sw-burger');
  const sidebar = document.getElementById('sw-sidebar');
  const overlay = document.getElementById('sw-overlay');

  if (!burger || !sidebar) return;

  function openMenu() {
    sidebar.classList.add('open');
    overlay && overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
  function closeMenu() {
    sidebar.classList.remove('open');
    overlay && overlay.classList.remove('open');
    document.body.style.overflow = '';
  }

  burger.addEventListener('click', (e) => {
    e.stopPropagation();
    sidebar.classList.contains('open') ? closeMenu() : openMenu();
  });

  overlay && overlay.addEventListener('click', closeMenu);

  document.querySelectorAll('.sw-nav-item').forEach(item => {
    item.addEventListener('click', () => {
      if (window.innerWidth <= 900) setTimeout(closeMenu, 200);
    });
  });
});
