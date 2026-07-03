// Sidebar toggle
const sidebar     = document.getElementById('sidebar');
const mainContent = document.getElementById('mainContent');
const toggle      = document.getElementById('sidebarToggle');

if (toggle) {
  toggle.addEventListener('click', () => {
    if (window.innerWidth <= 768) {
      sidebar.classList.toggle('open');
    } else {
      const isCollapsed = sidebar.style.width === '60px';
      sidebar.style.width      = isCollapsed ? '250px' : '60px';
      mainContent.style.marginLeft = isCollapsed ? '250px' : '60px';
      sidebar.querySelectorAll('.logo-text, .logo-title, .logo-sub, nav span, .nav-section-label, .sidebar-footer span')
        .forEach(el => el.style.display = isCollapsed ? '' : 'none');
    }
  });
}

// Auto-dismiss alerts
document.querySelectorAll('.alert').forEach(alert => {
  setTimeout(() => {
    const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
    if (bsAlert) bsAlert.close();
  }, 4000);
});

// Active nav highlight
const path = window.location.pathname;
document.querySelectorAll('.sidebar-nav .nav-link').forEach(link => {
  if (link.getAttribute('href') === path) link.classList.add('active');
});
