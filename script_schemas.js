// Schémas réseau : un bouton allume le chemin d'un flux et affiche ses étapes.
// Sans JavaScript, tous les dessins et toutes les explications restent visibles.
document.addEventListener('DOMContentLoaded', () => {
    const schemas = document.querySelectorAll('.sch');
    if (!schemas.length) return;

    schemas.forEach(sch => {
        const boutons = [...sch.querySelectorAll('.sch-choix button')];

        const montrer = bouton => {
            const flux = bouton.dataset.f;
            boutons.forEach(b => b.setAttribute('aria-pressed', String(b === bouton)));
            sch.querySelectorAll('.sch-texte').forEach(t => { t.hidden = t.dataset.f !== flux; });
            sch.querySelectorAll('.sch-svg').forEach(svg => {
                svg.classList.toggle('autre-etat', Boolean(bouton.dataset.etat) && svg.dataset.etat !== bouton.dataset.etat);
                let actif = null;
                svg.querySelectorAll('.sch-f').forEach(f => {
                    const oui = f.dataset.f === flux;
                    f.classList.toggle('actif', oui);
                    if (oui) actif = f;
                });
                const vifs = new Set(actif ? actif.dataset.de.split(' ') : []);
                svg.classList.toggle('choisi', Boolean(actif));
                svg.querySelectorAll('[data-n]').forEach(n => n.classList.toggle('vif', vifs.has(n.dataset.n)));
            });
        };

        boutons.forEach(b => b.addEventListener('click', () => montrer(b)));
        sch.classList.add('pilote');
        sch.querySelector('.sch-choix').hidden = false;
        montrer(boutons[0]);
    });

    // Les flux ne bougent que si le schéma est à l'écran
    const vue = new IntersectionObserver(entrees => {
        entrees.forEach(e => e.target.classList.toggle('en-vue', e.isIntersecting));
    });
    schemas.forEach(s => vue.observe(s));
});
