/**
 * ExamHall Pro — Dashboard JS
 * Count-up animations and progress bar fills
 */

document.addEventListener('DOMContentLoaded', () => {
    // Count-up animation for stat values
    const statValues = document.querySelectorAll('.stat-value[data-count]');
    statValues.forEach(el => {
        const target = parseFloat(el.dataset.count);
        const suffix = el.dataset.suffix || '';
        const duration = 1200;
        const start = performance.now();

        function animate(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            // Ease-out cubic
            const eased = 1 - Math.pow(1 - progress, 3);
            const current = Math.round(eased * target * 10) / 10;

            if (Number.isInteger(target)) {
                el.textContent = Math.round(eased * target) + suffix;
            } else {
                el.textContent = current.toFixed(1) + suffix;
            }

            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        }
        requestAnimationFrame(animate);
    });

    // Animate progress bars
    setTimeout(() => {
        document.querySelectorAll('.progress-fill').forEach(bar => {
            const width = bar.dataset.width;
            if (width) {
                bar.style.width = width + '%';
            }
        });
    }, 200);

    // Re-init Lucide icons (for dynamically added elements)
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
});
