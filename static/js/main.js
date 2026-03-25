document.addEventListener('DOMContentLoaded', () => {
    // Dismiss Alerts
    document.querySelectorAll('.close-alert').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const alert = e.target.closest('.alert');
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        });
    });

    // Mobile Sidebar Toggle
    const toggleBtn = document.getElementById('mobileSidebarToggle');
    const sidebar = document.getElementById('sidebar');
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('hidden');
        });
    }

    // Set Active Nav Items based on URL
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-item').forEach(link => {
        if (currentPath.includes(link.getAttribute('href'))) {
            // Very simple approach, for root might need exact match
            if (link.getAttribute('href') !== '/' || currentPath === '/') {
                link.classList.add('active');
            }
        }
    });
});
