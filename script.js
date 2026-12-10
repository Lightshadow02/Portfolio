document.addEventListener('DOMContentLoaded', () => {
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

    // ---------- Menu mobile ----------
    // Des transitions plutôt qu'une animation : un second appui en pleine
    // ouverture repart de l'état courant au lieu de sauter.
    const burger = document.querySelector('.burger');
    const menu = document.querySelector('.nav-links');

    if (burger && menu) {
        menu.querySelectorAll('li').forEach((li, i) => li.style.setProperty('--i', i));

        const setOpen = (open, { focusBurger = false } = {}) => {
            burger.setAttribute('aria-expanded', String(open));
            burger.classList.toggle('toggle', open);
            menu.classList.toggle('nav-active', open);
            document.body.classList.toggle('menu-open', open);
            if (!open && focusBurger) burger.focus();
        };
        const isOpen = () => menu.classList.contains('nav-active');

        burger.addEventListener('click', () => setOpen(!isOpen()));
        menu.querySelectorAll('a').forEach(link => link.addEventListener('click', () => setOpen(false)));
        document.addEventListener('keydown', e => {
            if (e.key === 'Escape' && isOpen()) setOpen(false, { focusBurger: true });
        });
        // Repasser en largeur bureau menu ouvert laisserait la page bloquée
        window.matchMedia('(min-width: 861px)').addEventListener('change', e => {
            if (e.matches) setOpen(false);
        });
    }

    // ---------- Section en cours dans la barre de navigation ----------
    const nav = document.querySelector('.navbar > nav');
    const spyLinks = [...document.querySelectorAll('.nav-links a[href^="#"]')];

    if (nav && spyLinks.length) {
        const indicator = document.createElement('span');
        indicator.className = 'nav-indicator';
        indicator.setAttribute('aria-hidden', 'true');
        nav.prepend(indicator);

        let current = null;
        const desktop = window.matchMedia('(min-width: 861px)');

        const moveTo = (link, animate) => {
            if (!link || !desktop.matches) {
                indicator.classList.remove('is-visible');
                return;
            }
            // Première apparition : on pose l'indicateur sans le faire glisser depuis la gauche
            const wasHidden = !indicator.classList.contains('is-visible');
            indicator.classList.toggle('no-slide', !animate || wasHidden);
            indicator.style.width = `${link.offsetWidth}px`;
            indicator.style.height = `${link.offsetHeight}px`;
            indicator.style.transform = `translate(${link.offsetLeft}px, ${link.offsetTop}px)`;
            indicator.classList.add('is-visible');
        };

        const setCurrent = link => {
            if (link === current) return;
            spyLinks.forEach(a => a.removeAttribute('aria-current'));
            if (link) link.setAttribute('aria-current', 'true');
            current = link;
            moveTo(link, true);
        };

        const sections = spyLinks
            .map(a => document.querySelector(a.getAttribute('href')))
            .filter(Boolean);

        // La section qui traverse le milieu de l'écran est la section en cours
        const visible = new Set();
        const observer = new IntersectionObserver(entries => {
            entries.forEach(entry => {
                if (entry.isIntersecting) visible.add(entry.target);
                else visible.delete(entry.target);
            });
            const section = sections.find(s => visible.has(s));
            setCurrent(section ? spyLinks.find(a => a.getAttribute('href') === `#${section.id}`) : null);
        }, { rootMargin: '-45% 0px -50% 0px' });
        sections.forEach(s => observer.observe(s));

        window.addEventListener('resize', () => moveTo(current, false));
        document.fonts?.ready.then(() => moveTo(current, false));
    }

    // ---------- Halo qui suit la souris sur les cartes de projets ----------
    const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
    if (finePointer.matches && !reduceMotion.matches) {
        document.querySelectorAll('.featured-project, .repo-card').forEach(card => {
            let frame = 0;
            card.addEventListener('pointermove', e => {
                if (frame) return;
                frame = requestAnimationFrame(() => {
                    frame = 0;
                    const r = card.getBoundingClientRect();
                    card.style.setProperty('--mx', `${e.clientX - r.left}px`);
                    card.style.setProperty('--my', `${e.clientY - r.top}px`);
                });
            });
        });
    }
});
