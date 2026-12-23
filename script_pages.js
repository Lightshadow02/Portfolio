// Pages Iron4Software, HomeLab et Nerysia.

// Section en cours : repérée dans la barre, qui défile pour la garder visible sur téléphone.
document.addEventListener('DOMContentLoaded', () => {
    const bar = document.getElementById('hl-nav');
    if (!bar) return;
    const links = [...bar.querySelectorAll('a[href^="#"]')];
    const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let current = null;

    const setCurrent = link => {
        if (link === current) return;
        links.forEach(a => a.removeAttribute('aria-current'));
        current = link;
        if (!link) return;
        link.setAttribute('aria-current', 'true');
        if (bar.scrollWidth > bar.clientWidth) {
            const left = link.parentElement.offsetLeft - (bar.clientWidth - link.offsetWidth) / 2;
            bar.scrollTo({ left, behavior: smooth ? 'smooth' : 'auto' });
        }
    };

    // La section qui traverse le milieu de l'écran est la section en cours
    const visible = new Set();
    const observer = new IntersectionObserver(entries => {
        entries.forEach(e => (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target)));
        setCurrent(links.find(a => [...visible].some(x => a.getAttribute('href') === `#${x.id}`)) || null);
    }, { rootMargin: '-45% 0px -50% 0px' });
    document.querySelectorAll('main section[id]').forEach(x => observer.observe(x));
});

// Les chiffres clés défilent jusqu'à leur valeur
// quand ils entrent à l'écran. Seuls les chiffres seuls sont animés
// (« 234 619 », « ≈ 352 000 », « 33,6 To ») ; « 2 VM + 7 LXC » reste tel quel.
document.addEventListener('DOMContentLoaded', () => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const NUMBER = /^(\D*?)(\d{1,3}(?:[   ]\d{3})+|\d+)(?:,(\d+))?(\D*)$/;
    const DURATION = 1100;
    const easeOut = t => 1 - Math.pow(1 - t, 4);

    const targets = [];
    document.querySelectorAll('.hl-stats b').forEach(el => {
        const text = el.textContent;
        const m = text.match(NUMBER);
        if (!m) return;
        const sep = (m[2].match(/[   ]/) || [' '])[0];
        const integer = Number(m[2].replace(/[   ]/g, ''));
        const decimals = m[3] ? m[3].length : 0;
        const value = integer + (decimals ? Number(`0.${m[3]}`) : 0);
        if (value < 10) return;
        targets.push({ el, text, prefix: m[1], suffix: m[4], sep, decimals, value });
    });
    if (!targets.length) return;

    const format = (t, n) => {
        const [int, dec] = n.toFixed(t.decimals).split('.');
        const grouped = int.replace(/\B(?=(\d{3})+(?!\d))/g, t.sep);
        return t.prefix + grouped + (dec ? `,${dec}` : '') + t.suffix;
    };

    const run = t => {
        const start = performance.now();
        const tick = now => {
            const p = Math.min(1, (now - start) / DURATION);
            t.el.textContent = p < 1 ? format(t, t.value * easeOut(p)) : t.text;
            if (p < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
    };

    const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (!entry.isIntersecting) return;
            observer.unobserve(entry.target);
            const t = targets.find(x => x.el === entry.target);
            if (t) run(t);
        });
    }, { threshold: 0.6 });

    targets.forEach(t => {
        t.el.textContent = format(t, 0);
        observer.observe(t.el);
    });

    // À l'impression, les chiffres pas encore vus ne doivent pas rester à zéro
    window.addEventListener('beforeprint', () => {
        targets.forEach(t => { t.el.textContent = t.text; observer.unobserve(t.el); });
    });
});
