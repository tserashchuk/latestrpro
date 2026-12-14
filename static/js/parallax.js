(() => {
    const scene = document.querySelector('[data-parallax]');
    if (!scene || !('IntersectionObserver' in window)) return;

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    let visible = false;
    let frame = 0;
    let x = 0;
    let y = 0;

    function draw() {
        frame = 0;
        const scroll = Math.min(36, Math.max(0, window.scrollY) * 0.09);
        scene.style.setProperty('--shift-x', `${x}px`);
        scene.style.setProperty('--shift-y', `${scroll + y}px`);
    }

    function schedule() {
        if (!frame) frame = requestAnimationFrame(draw);
    }

    function move(event) {
        if (event.pointerType !== 'mouse') return;
        x = (event.clientX / innerWidth - 0.5) * 14;
        y = (event.clientY / innerHeight - 0.5) * 10;
        schedule();
    }

    function update() {
        if (visible && !reduced.matches) {
            window.addEventListener('scroll', schedule, { passive: true });
            window.addEventListener('pointermove', move, { passive: true });
            schedule();
        } else {
            window.removeEventListener('scroll', schedule);
            window.removeEventListener('pointermove', move);
            cancelAnimationFrame(frame);
            frame = 0;
        }
    }

    reduced.addEventListener('change', update);
    new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        update();
    }, { rootMargin: '60px' }).observe(scene);
})();
