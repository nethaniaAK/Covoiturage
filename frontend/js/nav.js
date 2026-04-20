/* ============================================================
   SHAREWAY — nav.js
   Injecte la sidebar + burger + overlay dans chaque page app
   Usage : <script src="../js/nav.js"><\/script>
            puis appeler injectNav('accueil') après DOMContentLoaded
   ============================================================ */

function injectNav(activePage) {
  const navHTML = `
  <!-- Burger -->
  <button class="sw-burger" id="sw-burger" aria-label="Menu">
    <span></span><span></span><span></span>
  </button>
  <!-- Overlay -->
  <div class="sw-overlay" id="sw-overlay"></div>

  <!-- Sidebar -->
  <aside class="sw-sidebar" id="sw-sidebar">
    <div class="sw-sidebar-logo">
      <div class="sw-logo-icon">🚗</div>
      <div class="sw-logo-text">SHAREWAY</div>
    </div>

    <span class="sw-nav-label">Principal</span>
    <a href="Accueil.html"    class="sw-nav-item ${activePage==='accueil'?'active':''}"     >
      <div class="nav-icon">🏠</div><span>Accueil</span>
    </a>
    <a href="Recherches.html" class="sw-nav-item ${activePage==='recherches'?'active':''}"  >
      <div class="nav-icon">🔍</div><span>Rechercher</span>
    </a>
    <a href="Publier.html"    class="sw-nav-item ${activePage==='publier'?'active':''}"     >
      <div class="nav-icon">🚗</div><span>Publier un trajet</span>
    </a>

    <span class="sw-nav-label">Communication</span>
    <a href="Messagerie.html"     class="sw-nav-item ${activePage==='messagerie'?'active':''}" style="position:relative">
      <div class="nav-icon">💬</div><span>Messages</span>
      <div class="sw-notif-dot"></div>
    </a>
    <a href="Notifications.html"  class="sw-nav-item ${activePage==='notifications'?'active':''}" style="position:relative">
      <div class="nav-icon">🔔</div><span>Notifications</span>
      <div class="sw-notif-dot"></div>
    </a>

    <div class="sw-sidebar-bottom">
      <a href="Profil.html"     class="sw-nav-item ${activePage==='profil'?'active':''}"     >
        <div class="nav-icon">👤</div><span>Mon profil</span>
      </a>
      <a href="Parametres.html" class="sw-nav-item ${activePage==='parametres'?'active':''}" >
        <div class="nav-icon">⚙️</div><span>Paramètres</span>
      </a>
    </div>
  </aside>`;

  document.body.insertAdjacentHTML('afterbegin', navHTML);

  // Burger logic
  const burger  = document.getElementById('sw-burger');
  const sidebar = document.getElementById('sw-sidebar');
  const overlay = document.getElementById('sw-overlay');
  burger.addEventListener('click', e => {
    e.stopPropagation();
    sidebar.classList.toggle('open');
    overlay.classList.toggle('open');
    document.body.style.overflow = sidebar.classList.contains('open') ? 'hidden' : '';
  });
  overlay.addEventListener('click', () => {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
    document.body.style.overflow = '';
  });
}
