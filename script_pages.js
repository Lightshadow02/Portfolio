// Pages HomeLab et Nerysia : les chiffres clés défilent jusqu'à leur valeur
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
