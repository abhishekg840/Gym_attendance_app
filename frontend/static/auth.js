(function () {
  const token = localStorage.getItem('gym-token');
  if (!token && !['/', '/index.html'].includes(window.location.pathname)) {
    window.location.href = '/index.html';
  }

  document.addEventListener('DOMContentLoaded', () => {
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
      logoutBtn.addEventListener('click', () => {
        localStorage.removeItem('gym-token');
        window.location.href = '/index.html';
      });
    }

    const themeToggle = document.getElementById('theme-toggle');
    const root = document.documentElement;
    const savedTheme = localStorage.getItem('gym-theme');
    if (savedTheme === 'dark') {
      root.classList.add('dark-mode');
      if (themeToggle) themeToggle.checked = true;
    }

    if (themeToggle) {
      themeToggle.addEventListener('change', () => {
        if (themeToggle.checked) {
          root.classList.add('dark-mode');
          localStorage.setItem('gym-theme', 'dark');
        } else {
          root.classList.remove('dark-mode');
          localStorage.setItem('gym-theme', 'light');
        }
      });
    }
  });
})();