#!/usr/bin/env python3
"""Icônes du site : ne garde de Font Awesome que celles qui servent.

Vérifier (fait à chaque déploiement, sans dépendance) :
    python3 tools/icones.py

Régénérer après avoir ajouté une icône dans une page :
    pip install fonttools brotli
    npm pack @fortawesome/fontawesome-free@6.7.1 && tar xzf fortawesome-*.tgz
    python3 tools/icones.py package
"""
import hashlib
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "assets" / "fonts"
FAMILLES = {"fas": ("fa-solid-900", "icones-pleines", 900), "fab": ("fa-brands-400", "icones-marques", 400)}


def icones_utilisees():
    vues = {"fas": set(), "fab": set()}
    for page in RACINE.glob("*.html"):
        for style, nom in re.findall(r"\b(fa[a-z]) fa-([a-z0-9-]+)", page.read_text(encoding="utf-8")):
            if style not in vues:
                sys.exit(f"{page.name} : style « {style} » non pris en charge (utiliser fas ou fab)")
            vues[style].add(nom)
    return vues


def verifier():
    css = (SORTIE / "icones.css").read_text(encoding="utf-8")
    presentes = set(re.findall(r"\.fa-([a-z0-9-]+)::before", css))
    manquantes = sorted(set().union(*icones_utilisees().values()) - presentes)
    if manquantes:
        sys.exit("Icônes absentes de assets/fonts/icones.css : " + ", ".join(manquantes)
                 + "\nRégénérer avec tools/icones.py (voir l'en-tête du script).")
    print("Icônes : toutes présentes.")


def generer(source):
    from fontTools import subset
    from fontTools.ttLib import TTFont

    css = (source / "css" / "all.css").read_text(encoding="utf-8")
    codes = {}
    for selecteurs, code in re.findall(r"([^{}]+)\{\s*--fa: \"\\([0-9a-f]+)\"", css):
        for nom in re.findall(r"\.fa-([a-z0-9-]+)", selecteurs):
            codes[nom] = code

    regles = [
        "/* Généré par tools/icones.py : ne pas modifier à la main.",
        "   Icônes : Font Awesome Free 6.7.1, https://fontawesome.com",
        "   (dessins CC BY 4.0, polices SIL OFL 1.1, voir LICENCES.txt). */",
    ]
    for style, (fichier, nom_sortie, graisse) in FAMILLES.items():
        noms = sorted(icones_utilisees()[style])
        inconnues = [n for n in noms if n not in codes]
        if inconnues:
            sys.exit("Icônes inconnues de Font Awesome : " + ", ".join(inconnues))
        police = TTFont(source / "webfonts" / f"{fichier}.woff2")
        options = subset.Options(flavor="woff2", layout_features=[], name_IDs=[0, 1, 2, 4, 6, 13, 14])
        tri = subset.Subsetter(options)
        tri.populate(unicodes=[int(codes[n], 16) for n in noms])
        tri.subset(police)
        # L'OFL réserve le nom « Font Awesome » aux polices non modifiées
        for champ in police["name"].names:
            if champ.nameID in (1, 4, 6):
                champ.string = nom_sortie
        police.flavor = "woff2"
        police.save(SORTIE / f"{nom_sortie}.woff2")
        # Empreinte dans l'adresse : une police régénérée n'est pas masquée par le cache
        version = hashlib.sha256((SORTIE / f"{nom_sortie}.woff2").read_bytes()).hexdigest()[:8]
        regles.append(
            f"@font-face {{ font-family: '{nom_sortie}'; font-style: normal; font-weight: {graisse}; "
            f"font-display: block; src: url('{nom_sortie}.woff2?v={version}') format('woff2'); }}")
        regles.append(f".{style} {{ font-family: '{nom_sortie}'; font-weight: {graisse}; }}")
        regles += [f".fa-{n}::before {{ content: '\\{codes[n]}'; }}" for n in noms]
    regles.append(
        ".fas, .fab { display: inline-block; font-style: normal; font-variant: normal; line-height: 1; "
        "text-rendering: auto; -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }")
    (SORTIE / "icones.css").write_text("\n".join(regles) + "\n", encoding="utf-8")
    for f in sorted(SORTIE.iterdir()):
        print(f"{f.name:28} {f.stat().st_size:>7} octets")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        generer(Path(sys.argv[1]))
    verifier()
