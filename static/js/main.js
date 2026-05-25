/* ══════════════════════════════════════════════
   INFORMESPRO · JAVASCRIPT PRINCIPAL
   ══════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function() {
    // ─── Sidebar Toggle ───
    const sidebar = document.getElementById('sidebar');
    const toggleBtn = document.getElementById('sidebarToggle');

    if (sidebar && toggleBtn) {
        toggleBtn.addEventListener('click', function() {
            sidebar.classList.toggle('collapsed');
            this.textContent = sidebar.classList.contains('collapsed') ? '▶' : '◀';
            // Forzar redibujado de gráficos
            window.dispatchEvent(new Event('resize'));
        });
    }

    // ─── Auto-cerrar flash messages ───
    document.querySelectorAll('.flash-message').forEach(function(msg) {
        setTimeout(function() {
            if (msg.parentElement) {
                msg.style.transition = 'opacity 0.3s, transform 0.3s';
                msg.style.opacity = '0';
                msg.style.transform = 'translateY(-10px)';
                setTimeout(function() { msg.remove(); }, 300);
            }
        }, 5000);
    });
});
