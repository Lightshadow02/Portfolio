#!/usr/bin/env python3
"""Schémas réseau du site : dessinés ici, écrits en SVG dans les pages.

    python3 tools/schemas.py             réécrit les schémas dans les pages
    python3 tools/schemas.py --verifier  échoue si une page n'est pas à jour

Chaque schéma existe en deux dessins : « large » (ordinateur) et « haut »
(téléphone). Un clic sur un flux allume son chemin (script_schemas.js).
Les pages gardent un emplacement : <!-- schema:nom --> ... <!-- /schema:nom -->
"""
import re
import sys
from html import escape
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
LOGOS = "assets/icons/"

# Pictogrammes 24 x 24, au trait (les logos viennent de assets/icons)
PICTOS = {
    "pare-feu": '<path d="M3 5h18v14H3zM3 9.7h18M3 14.3h18M9 5v4.7M15 5v4.7M6 9.7v4.6M12 9.7v4.6M18 9.7v4.6M9 14.3V19M15 14.3V19"/>',
    "switch": '<path d="M4 9h13M14 6l3 3-3 3M20 15H7M10 12l-3 3 3 3"/>',
    "internet": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3.6 6 3.6 9s-.6 6-3.6 9c-3-3-3.6-6-3.6-9S9 6 12 3z"/>',
    "box": '<path d="M4 14h16v6H4zM7.5 17h.01M11 17h.01M12 14V9M8.5 6.5a5 5 0 0 1 7 0M6 4a8.5 8.5 0 0 1 12 0"/>',
    "serveur": '<path d="M4 4h16v7H4zM4 13h16v7H4zM7.5 7.5h.01M7.5 16.5h.01M11 7.5h6M11 16.5h6"/>',
    "poste": '<path d="M3 4h18v12H3zM9 20h6M12 16v4"/>',
    "portable": '<path d="M5 5h14v10H5zM2.5 19h19l-1.8-4H4.3z"/>',
    "nas": '<path d="M5 3h14v18H5zM8 6.5h8M8 10h8M8 13.5h8M8.5 17.5h.01M12 17.5h3.5"/>',
    "disque": '<path d="M4 5h16v14H4zM16.5 15.5h.01"/><circle cx="10.5" cy="12" r="4"/><circle cx="10.5" cy="12" r=".6"/>',
    "cadenas": '<path d="M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3M12 14.5v2"/>',
    "bouclier": '<path d="M12 3l7.5 2.8v5.4c0 4.7-3.1 8-7.5 9.8-4.4-1.8-7.5-5.1-7.5-9.8V5.8zM8.8 12l2.3 2.3 4.2-4.5"/>',
    "loupe": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "visio": '<path d="M3 6h12v12H3zM15 10.5l6-3.5v10l-6-3.5"/>',
    "crayon": '<path d="M4 20l1-4.5L16 4.5l3.5 3.5L8.5 19zM13.5 7l3.5 3.5"/>',
    "joueur": '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c.8-4.2 3.8-6 7.500-6s6.700 1.800 7.500 6"/>',
    "aiguillage": '<path d="M3 12h5l5-6h7M8 12l5 6h7M17.500 3.500L20 6l-2.500 2.500M17.500 15.500L20 18l-2.500 2.500"/>',
    "monde": '<path d="M12 3l8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9"/>',
    "tableau": '<path d="M3 4h18v16H3zM3 9h18M9 9v11M12.500 13h5M12.500 16.500h3.500"/>',
    "site": '<path d="M3 4h18v16H3zM3 8.500h18M6 6.300h.01M8.500 6.300h.01M7 12.500h10M7 16h6"/>',
    "depot": '<circle cx="6.500" cy="5.500" r="2.300"/><circle cx="6.500" cy="18.500" r="2.300"/><circle cx="17.500" cy="8.500" r="2.300"/><path d="M6.500 7.800v8.400M17.500 10.800c0 3.700-4 4.200-9 5.200"/>',
    "essai": '<path d="M9 3h6M10 3v6L4.500 19.500h15L14 9V3M7.500 14.500h9"/>',
    "colis": '<path d="M12 3l8 4v10l-8 4-8-4V7zM4 7l8 4 8-4M12 11v10M8 5l8 4"/>',
    "retire": '<path d="M4 4h16v7H4zM4 13h16v7H4zM2 22L22 2"/>',
}


def n(v):
    """Nombre court : 12.0 -> 12."""
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Vue:
    """Un dessin. Les coordonnées sont en pixels du viewBox."""

    def __init__(self, nom, largeur, hauteur, forme, etat=""):
        self.nom, self.l, self.h, self.forme, self.etat = nom, largeur, hauteur, forme, etat
        self.fond, self.traits, self.devant, self.flux, self.etiq = [], [], [], [], []
        self.boites, self.chemins, self.bouts, self.flechages = {}, {}, {}, set()

    # --- Zones, textes ---
    def zone(self, x, y, l, h, titre="", sous="", ton="", bout=False, style="", en_ligne=False):
        """Un réseau : cadre teinté. `bout` : sous-titre calé à droite."""
        c = f"sch-z {ton} {style}".strip()
        s = f'<g class="{c}"><rect x="{n(x)}" y="{n(y)}" width="{n(l)}" height="{n(h)}" rx="14"/>'
        if titre:
            s += f'<text class="zt" x="{n(x + 14)}" y="{n(y + 23)}">{escape(titre)}</text>'
        if sous and bout:
            s += f'<text class="zs" x="{n(x + l - 14)}" y="{n(y + 23)}" text-anchor="end">{escape(sous)}</text>'
        elif sous:
            s += f'<text class="zs" x="{n(x + 14)}" y="{n(y + 39)}">{escape(sous)}</text>'
        self.fond.append(s + "</g>")

    def texte(self, x, y, t, cls="ts", ancre="start"):
        a = "" if ancre == "start" else f' text-anchor="{ancre}"'
        self.devant.append(f'<text class="{cls}" x="{n(x)}" y="{n(y)}"{a}>{escape(t)}</text>')

    def _image(self, icone, x, y, t):
        if "." in icone:
            return f'<image href="{LOGOS}{icone}" x="{n(x)}" y="{n(y)}" width="{t}" height="{t}"/>'
        return f'<use href="#sch-{icone}" x="{n(x)}" y="{n(y)}" width="{t}" height="{t}"/>'

    # --- Équipements ---
    def tuile(self, id, x, y, icone, titre, sous="", ton="", place="bas", t=56):
        """Équipement réseau : carré centré en (x, y), nom à côté."""
        r = t / 2
        self.boites[id] = (x - r, y - r, t, t)
        i = 30 if t > 50 else 20
        s = (f'<g class="sch-n {ton}" data-n="{id}"><rect class="tu" x="{n(x - r)}" y="{n(y - r)}" width="{t}" height="{t}" rx="{14 if t > 50 else 9}"/>'
             + self._image(icone, x - i / 2, y - i / 2, i))
        px, py, a = {
            "bas": (x, y + r + 18, "middle"), "bd": (x + 12, y + r + 18, "start"),
            "d": (x + r + 11, y - 2 if sous else y + 5, "start"), "g": (x - r - 11, y - 2 if sous else y + 5, "end"),
            "haut": (x, y - r - (24 if sous else 9), "middle"), "hd": (x + 12, y - r - (24 if sous else 9), "start"),
        }[place]
        a = "" if a == "start" else f' text-anchor="{a}"'
        if titre:
            s += f'<text class="tt" x="{n(px)}" y="{n(py)}"{a}>{escape(titre)}</text>'
        if sous:
            s += f'<text class="ts" x="{n(px)}" y="{n(py + 16)}"{a}>{escape(sous)}</text>'
        self.devant.append(s + "</g>")

    def commut(self, id, x, y, titre, sous="", place="haut"):
        """Commutateur virtuel (vmbr) : petit boîtier posé sur le lien."""
        self.boites[id] = (x - 19, y - 13, 38, 26)
        s = (f'<g class="sch-n sw" data-n="{id}"><rect class="tu" x="{n(x - 19)}" y="{n(y - 13)}" width="38" height="26" rx="7"/>'
             + self._image("switch", x - 10, y - 10, 20))
        px, py, a = {"haut": (x, y - (35 if sous else 21), ' text-anchor="middle"'), "hd": (x + 12, y - (35 if sous else 21), ""),
                     "d": (x + 30, y - 2 if sous else y + 5, ""), "bas": (x, y + 30, ' text-anchor="middle"')}[place]
        s += f'<text class="tc" x="{n(px)}" y="{n(py)}"{a}>{escape(titre)}</text>'
        if sous:
            s += f'<text class="ts" x="{n(px)}" y="{n(py + 15)}"{a}>{escape(sous)}</text>'
        self.devant.append(s + "</g>")

    def ligne(self, id, x, y, l, icone, titre, sous="", ton="", h=46):
        """Machine ou service : carte horizontale, coin haut gauche en (x, y)."""
        self.boites[id] = (x, y, l, h)
        i = 24
        s = (f'<g class="{f"sch-n li {ton}".strip()}" data-n="{id}"><rect class="tu" x="{n(x)}" y="{n(y)}" width="{n(l)}" height="{n(h)}" rx="10"/>'
             + self._image(icone, x + 10, y + h / 2 - i / 2, i))
        ty = y + h / 2 + (-3 if sous else 5)
        s += f'<text class="tt" x="{n(x + 43)}" y="{n(ty)}">{escape(titre)}</text>'
        if sous:
            s += f'<text class="ts" x="{n(x + 43)}" y="{n(ty + 15)}">{escape(sous)}</text>'
        self.devant.append(s + "</g>")

    def puce(self, x, y, l, icone, titre, ton="", de="pf"):
        """Fonction d'un équipement : petite étiquette."""
        self.devant.append(f'<g class="sch-p {ton}" data-n="{de}"><rect x="{n(x)}" y="{n(y)}" width="{n(l)}" height="28" rx="8"/>'
                           + self._image(icone, x + 7, y + 6, 16) + f'<text x="{n(x + 29)}" y="{n(y + 18.5)}">{escape(titre)}</text></g>')

    # --- Liens ---
    def _ancre(self, ref):
        """« web.b+10 » : côté bas de web, décalé de 10. « 120,40 » : un point."""
        if "," in ref:
            x, y = ref.split(",")
            return float(x), float(y), ""
        m = re.fullmatch(r"([\w-]+)\.([hbgd])([+-]\d+)?", ref)
        x, y, l, h = self.boites[m[1]]
        d = float(m[3] or 0)
        return {"h": (x + l / 2 + d, y, "v"), "b": (x + l / 2 + d, y + h, "v"),
                "g": (x, y + h / 2 + d, "h"), "d": (x + l, y + h / 2 + d, "h")}[m[2]]

    def lien(self, id, a, b, ton="", via=(), mi=None, style="", cache=False, fleche=False):
        """Câble à angle droit de a vers b. `cache` : visible seulement dans un flux."""
        xa, ya, sa = self._ancre(a)
        xb, yb, sb = self._ancre(b)
        pts = [(xa, ya)]
        if via:
            pts += list(via)
        elif abs(xa - xb) > 0.5 and abs(ya - yb) > 0.5:
            if sa == "h" and sb in ("h", ""):
                m = mi if mi is not None else (xa + xb) / 2
                pts += [(m, ya), (m, yb)]
            elif sa == "v" and sb in ("v", ""):
                m = mi if mi is not None else (ya + yb) / 2
                pts += [(xa, m), (xb, m)]
            else:
                pts.append((xb, ya) if sa == "h" else (xa, yb))
        pts.append((xb, yb))
        self.chemins[id] = pts
        self.bouts[id] = [r.split(".")[0] for r in (a, b) if "," not in r]
        if fleche:
            self.flechages.add(id)
        if not cache:
            self.traits.append(f'<path class="sch-l {ton} {style}'.rstrip() + f'" data-l="{id}" d="{self._d(pts)}"/>')
            if fleche:
                self.traits.append(self._pointe(pts, f"sch-a {ton}".strip()))

    @staticmethod
    def _pointe(pts, cls):
        """Pointe de flèche posée au bout d'un lien."""
        (x0, y0), (x, y) = pts[-2:]
        k = 8
        ux, uy = (0 if abs(x - x0) < 0.5 else (1 if x > x0 else -1)), (0 if abs(y - y0) < 0.5 else (1 if y > y0 else -1))
        a, b = (x - k * ux - 5 * uy, y - k * uy - 5 * ux), (x - k * ux + 5 * uy, y - k * uy + 5 * ux)
        return f'<path class="{cls}" d="M{n(x)} {n(y)}L{n(a[0])} {n(a[1])}L{n(b[0])} {n(b[1])}z"/>'

    @staticmethod
    def _d(pts, r=9):
        """Polyligne aux coins arrondis."""
        d = f"M{n(pts[0][0])} {n(pts[0][1])}"
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1:i + 2]
            l0, l2 = abs(x1 - x0) + abs(y1 - y0), abs(x2 - x1) + abs(y2 - y1)
            k = min(r, l0 / 2, l2 / 2)
            if k < 0.5:
                d += f"L{n(x1)} {n(y1)}"
                continue
            ax, ay = x1 - k * (x1 - x0) / l0, y1 - k * (y1 - y0) / l0
            bx, by = x1 + k * (x2 - x1) / l2, y1 + k * (y2 - y1) / l2
            d += f"L{n(ax)} {n(ay)}Q{n(x1)} {n(y1)} {n(bx)} {n(by)}"
        return d + f"L{n(pts[-1][0])} {n(pts[-1][1])}"

    def etiquette(self, x, y, t, ton="", ancre="middle"):
        """Petit texte de câble (port, réseau), sur une pastille opaque."""
        l = len(t) * 6.7 + 12
        x0 = {"middle": x - l / 2, "start": x, "end": x - l}[ancre]
        self.etiq.append(f'<g class="sch-e {ton}"><rect x="{n(x0)}" y="{n(y - 9)}" width="{n(l)}" height="18" rx="5"/>'
                           f'<text x="{n(x0 + l / 2)}" y="{n(y + 4)}" text-anchor="middle">{escape(t)}</text></g>')

    def parcours(self, id, liens, etapes=(), plus=(), ton=""):
        """Un flux : les liens empruntés (« -id » = à l'envers) et ses numéros."""
        s, noeuds = "", set(plus)
        for ref in liens:
            inv, cle = ref.startswith("-"), ref.lstrip("-")
            pts = self.chemins[cle][::-1] if inv else self.chemins[cle]
            noeuds.update(self.bouts[cle])
            s += f'<path class="fh" d="{self._d(pts)}"/><path class="ff" d="{self._d(pts)}"/>'
            if cle in self.flechages:
                s += self._pointe(pts, "fp")
        for num, x, y in etapes:
            s += (f'<g class="fn"><circle cx="{n(x)}" cy="{n(y)}" r="11"/>'
                  f'<text x="{n(x)}" y="{n(y + 4.5)}" text-anchor="middle">{num}</text></g>')
        self.flux.append(f'<g class="sch-f {ton}" data-f="{id}" data-de="{" ".join(sorted(noeuds))}">{s}</g>')

    def svg(self, titre, desc):
        e = f' data-etat="{self.etat}"' if self.etat else ""
        return (f'<svg class="sch-svg {self.forme}"{e} viewBox="0 0 {self.l} {self.h}" role="img" aria-labelledby="{self.nom}-t {self.nom}-d">\n'
                f'<title id="{self.nom}-t">{escape(titre)}</title>\n<desc id="{self.nom}-d">{escape(desc)}</desc>\n'
                + "\n".join(self.fond + self.traits + self.devant + self.flux + self.etiq) + "\n</svg>")


# =====================================================================
#  DMZ à trois niveaux
# =====================================================================
def dmz_large():
    v = Vue("dmz-l", 1120, 650, "large")
    v.zone(330, 402, 254, 236, "DMZ publique", ton="bleu")
    v.zone(598, 402, 206, 236, "DMZ données", ton="violet")
    v.zone(826, 180, 282, 458, "LAN interne", ton="vert")
    v.zone(396, 12, 408, 140, "Administration", ton="ambre")

    v.tuile("net", 60, 300, "internet", "Internet", "VMBR 0")
    v.tuile("pfe", 210, 300, "pfsense.svg", "PF-externe", "1er pare-feu", "rouge")
    v.commut("v5", 335, 300, "VMBR 5", "10.13.21.0")
    v.tuile("pfm", 460, 300, "pfsense.svg", "PF-interm", "2e pare-feu", "rouge", "bd")
    v.commut("v6", 580, 300, "VMBR 6", "10.13.20.0")
    v.tuile("pfi", 700, 300, "pfsense.svg", "PF-interne", "3e pare-feu", "rouge", "bd")

    v.commut("v10", 460, 456, "VMBR 10", "10.13.17.0", "hd")
    v.tuile("wg", 396, 555, "wireguard.svg", "WireGuard", "Debian 11")
    v.tuile("web", 520, 555, "apache.svg", "Web externe", "Apache")
    v.commut("v11", 700, 456, "VMBR 11", "10.13.19.0", "hd")
    v.tuile("bdd", 700, 555, "mariadb.svg", "Base de données", "MariaDB")

    v.tuile("pfa", 460, 86, "pfsense.svg", "PF-admin", "", "ambre", "bd")
    v.commut("v9", 566, 86, "VMBR 9", "10.13.2.0")
    v.ligne("adm", 642, 32, 148, "debian.svg", "Poste admin", "Debian")
    v.ligne("zbx", 642, 92, 148, "zabbix.svg", "Zabbix", "supervision")
    v.commut("v8", 460, 205, "VMBR 8 · 10.13.1.0", "", "hd")

    v.commut("v7", 868, 300, "VMBR 7", "10.13.18.0")
    v.commut("hpe", 966, 300, "HPE", "", "haut")
    v.commut("cis", 1052, 300, "Cisco", "", "bas")
    v.ligne("vlan", 958, 208, 138, "poste", "2 VLAN", "130 et 140")
    v.commut("v300", 966, 402, "VMBR 300", "172.17.13.0", "hd")
    v.ligne("fic", 868, 450, 226, "serveur", "LABANU", "fichiers des utilisateurs")
    v.ligne("rez", 868, 510, 226, "serveur", "Rezolab")
    v.ligne("bak", 868, 570, 226, "disque", "SRVBACKUP", "sauvegardes")

    v.lien("a", "net.d", "pfe.g")
    v.lien("b", "pfe.d", "v5.g")
    v.lien("c", "v5.d", "pfm.g")
    v.lien("d", "pfm.d", "v6.g")
    v.lien("e", "v6.d", "pfi.g")
    v.lien("f", "pfi.d", "v7.g")
    v.lien("g", "v7.d", "hpe.g")
    v.lien("h", "hpe.d", "cis.g")
    v.lien("i", "cis.h", "1052,254")
    v.bouts["i"] = ["cis", "vlan"]
    v.lien("j", "hpe.b", "v300.h")
    v.lien("k", "v300.g", "fic.g", via=[(846, 402), (846, 473)])
    v.lien("k2", "v300.g", "rez.g", via=[(846, 402), (846, 533)])
    v.lien("k3", "v300.g", "bak.g", via=[(846, 402), (846, 593)])
    v.lien("l", "pfm.b", "v10.h")
    v.lien("m", "v10.g", "wg.h")
    v.lien("o", "v10.d", "web.h")
    v.lien("p", "pfi.b", "v11.h")
    v.lien("q", "v11.b", "bdd.h")
    v.lien("r", "v8.g", "pfe.h", "ambre")
    v.lien("s", "v8.b", "pfm.h", "ambre")
    v.lien("t", "v8.d", "pfi.h", "ambre")
    v.lien("u", "pfa.b", "v8.h", "ambre")
    v.lien("w", "v9.g", "pfa.d", "ambre")
    v.lien("x", "adm.g", "v9.d", "ambre", mi=614)
    v.lien("y", "zbx.g", "v9.d", "ambre", mi=614)

    v.parcours("web", ["a", "b", "c", "l", "o", "d", "e", "p", "q"],
               [(1, 135, 300), (2, 398, 300), (3, 520, 496), (4, 640, 300)], ["v5", "v10", "v6", "v11"], "bleu")
    v.parcours("vpn", ["a", "b", "c", "l", "m", "d", "e", "f", "g", "j", "k"],
               [(1, 135, 300), (2, 398, 300), (3, 396, 496), (4, 846, 440)], ["v5", "v10", "v6", "v7", "hpe", "v300"], "vert")
    v.parcours("admin", ["x", "w", "u", "r", "s", "t"],
               [(1, 614, 72), (2, 460, 160), (3, 330, 205)], ["v8", "v9"], "ambre")
    return v


def dmz_haut():
    v = Vue("dmz-h", 360, 1220, "haut")
    v.zone(168, 262, 184, 176, "DMZ publique", "VMBR 10 · 10.13.17.0", "bleu")
    v.zone(168, 486, 184, 112, "DMZ données", "VMBR 11 · 10.13.19.0", "violet")
    v.zone(40, 646, 312, 354, "", ton="vert")
    v.texte(92, 672, "LAN interne", "zt vert")
    v.zone(40, 1024, 312, 182, "", ton="ambre")
    v.texte(110, 1050, "Administration", "zt ambre")

    v.tuile("net", 72, 42, "internet", "Internet", "visiteur ou client VPN", place="d")
    v.tuile("pfe", 72, 142, "pfsense.svg", "PF-externe", "1er pare-feu", "rouge", "d")
    v.commut("v5", 72, 222, "VMBR 5", "", "d")
    v.tuile("pfm", 72, 310, "pfsense.svg", "PF-interm", "2e niveau", "rouge", "bd")
    v.ligne("wg", 180, 312, 160, "wireguard.svg", "WireGuard", "Debian 11")
    v.ligne("web", 180, 374, 160, "apache.svg", "Web externe", "Apache")
    v.commut("v6", 72, 440, "VMBR 6", "", "d")
    v.tuile("pfi", 72, 532, "pfsense.svg", "PF-interne", "3e niveau", "rouge", "bd")
    v.ligne("bdd", 180, 538, 160, "mariadb.svg", "Données", "MariaDB")
    v.commut("v7", 72, 712, "VMBR 7 · 10.13.18.0", "", "d")
    v.ligne("cis", 110, 742, 230, "switch", "HPE et Cisco", "VLAN 130 et 140")
    v.ligne("fic", 110, 806, 230, "serveur", "LABANU", "fichiers · 172.17.13.1")
    v.ligne("rez", 110, 870, 230, "serveur", "Rezolab", "VMBR 300")
    v.ligne("bak", 110, 934, 230, "disque", "SRVBACKUP", "sauvegardes")
    v.tuile("pfa", 72, 1096, "pfsense.svg", "PF-admin", "VMBR 8 · 10.13.1.0", "ambre", "d")
    v.ligne("adm", 110, 1142, 230, "debian.svg", "Poste admin et Zabbix", "VMBR 9 · 10.13.2.0")

    v.lien("a", "net.b", "pfe.h")
    v.lien("b", "pfe.b", "v5.h")
    v.lien("c", "v5.b", "pfm.h")
    v.lien("m", "pfm.d", "wg.g", mi=158)
    v.lien("o", "pfm.d", "web.g", mi=158)
    v.lien("d", "pfm.b", "v6.h")
    v.lien("e", "v6.b", "pfi.h")
    v.lien("q", "pfi.d", "bdd.g", mi=158)
    v.lien("f", "pfi.b", "v7.h")
    v.lien("g", "v7.b", "cis.g")
    v.lien("k", "v7.b", "fic.g")
    v.lien("k2", "v7.b", "rez.g")
    v.lien("k3", "v7.b", "bak.g")
    v.lien("r", "pfa.g", "pfe.g", "ambre", via=[(16, 1096), (16, 142)])
    v.lien("s", "pfa.g", "pfm.g", "ambre", via=[(16, 1096), (16, 310)])
    v.lien("t", "pfa.g", "pfi.g", "ambre", via=[(16, 1096), (16, 532)])
    v.lien("x", "adm.g", "pfa.b", "ambre")

    v.parcours("web", ["a", "b", "c", "o", "d", "e", "q"], [(1, 72, 92), (2, 72, 260), (3, 158, 372), (4, 72, 484)], ["v5", "v6"], "bleu")
    v.parcours("vpn", ["a", "b", "c", "m", "d", "e", "f", "k"], [(1, 72, 92), (2, 72, 260), (3, 158, 326), (4, 72, 780)], ["v5", "v6", "v7"], "vert")
    v.parcours("admin", ["x", "r", "s", "t"], [(1, 72, 1146), (2, 16, 1040), (3, 16, 226)], [], "ambre")
    return v


# =====================================================================
#  Iron4Software : l'attaque, puis après durcissement
# =====================================================================
def iron_avant_large():
    v = Vue("iron-a-l", 1120, 452, "large", "avant")
    v.zone(12, 62, 200, 376, "Côté Internet", "192.168.1.0/24")
    v.zone(388, 62, 720, 376, "Réseau à plat", "10.0.0.0/24")
    v.tuile("kali", 140, 250, "kali.svg", "Marcus", "l'attaquant · Kali", "rouge")
    v.tuile("pf", 300, 250, "pfsense.svg", "pfSense", "seul filtrage", "")
    v.commut("sw", 440, 250, "vmbr40", "", "bas")
    v.tuile("web", 600, 150, "apache.svg", "Serveur web", "Ubuntu, Docker, Apache", "rouge", "d")
    v.tuile("dc", 880, 150, "windows.svg", "Contrôleur de domaine", "Windows Server 2019", "ambre", "d")
    v.tuile("pc", 600, 350, "windows.svg", "Poste du PDG", "Windows 10", "rouge", "d")
    v.tuile("spl", 880, 350, "splunk.svg", "Splunk (SIEM)", "0 événement reçu", "eteinte", "d")
    v.lien("a", "kali.d", "pf.g")
    v.lien("b", "pf.d", "sw.g")
    v.lien("c", "sw.d", "web.b")
    v.lien("d", "sw.d", "pc.h")
    v.lien("e", "sw.d", "dc.b")
    v.lien("f", "sw.d", "spl.h")
    v.lien("tun", "web.h", "kali.h", via=[(600, 34), (140, 34)], cache=True, fleche=True)
    v.lien("ad", "web.b+14", "dc.b-14", via=[(614, 226), (866, 226)], cache=True, fleche=True)
    v.lien("pdg", "web.b-14", "pc.h-14", cache=True, fleche=True)
    v.etiquette(300, 34, "tunnel Chisel", "rouge")
    v.parcours("attaque", ["a", "b", "c", "tun", "ad", "pdg"],
               [(1, 220, 250), (2, 556, 122), (3, 440, 34), (4, 740, 226), (5, 586, 292), (6, 556, 378)], ["sw", "spl"], "rouge")
    return v


def iron_avant_haut():
    v = Vue("iron-a-h", 360, 690, "haut", "avant")
    v.zone(40, 12, 312, 92)
    v.zone(40, 244, 312, 434, "", ton="")
    v.texte(110, 270, "Réseau à plat", "zt")
    v.texte(110, 286, "vmbr40 · 10.0.0.0/24", "zs")
    v.tuile("kali", 78, 58, "kali.svg", "Marcus, l'attaquant", "Kali · 192.168.1.0/24", "rouge", "d")
    v.tuile("pf", 78, 176, "pfsense.svg", "pfSense", "seul filtrage", "", "d")
    v.commut("sw", 78, 276, "", "", "d")
    v.ligne("web", 120, 308, 220, "apache.svg", "Serveur web", "Ubuntu, Docker, Apache", "rouge", 54)
    v.ligne("dc", 120, 402, 220, "windows.svg", "Contrôleur AD", "Windows Server 2019", "ambre", 54)
    v.ligne("pc", 120, 496, 220, "windows.svg", "Poste du PDG", "Windows 10", "rouge", 54)
    v.ligne("spl", 120, 590, 220, "splunk.svg", "Splunk (SIEM)", "0 événement reçu", "eteinte", 54)
    v.lien("a", "kali.b", "pf.h")
    v.lien("b", "pf.b", "sw.h")
    v.lien("c", "sw.b", "web.g")
    v.lien("e", "sw.b", "dc.g")
    v.lien("d", "sw.b", "pc.g")
    v.lien("f", "sw.b", "spl.g")
    v.lien("tun", "web.g-16", "kali.g", via=[(20, 319), (20, 58)], cache=True, fleche=True)
    v.lien("ad", "web.b+40", "dc.h+40", cache=True, fleche=True)
    v.lien("pdg", "web.d-0", "pc.d-0", via=[(348, 335), (348, 523)], cache=True, fleche=True)
    v.parcours("attaque", ["a", "b", "c", "tun", "ad", "pdg"],
               [(1, 78, 120), (2, 120, 351), (3, 20, 176), (4, 270, 382), (5, 341, 470), (6, 120, 538)], ["sw", "spl"], "rouge")
    return v


def iron_apres_large():
    v = Vue("iron-b-l", 1120, 452, "large", "apres")
    v.zone(12, 62, 200, 376, "Côté Internet", "192.168.1.0/24")
    v.zone(648, 26, 460, 190, "Interne", "10.0.20.0/24 · prévu", "bleu", True, "cible")
    v.zone(648, 252, 460, 186, "Supervision", "10.0.30.0/24 · prévu", "vert", True, "cible")
    v.tuile("kali", 112, 170, "kali.svg", "Marcus", "rien d'exposé", "eteinte")
    v.tuile("web", 112, 340, "retire", "Serveur web", "débranché", "eteinte")
    v.ligne("pf", 300, 138, 282, "pfsense.svg", "pfSense", "filtre, journalise", "accent", 64)
    v.puce(478, 156, 92, "snort.svg", "Snort IDS", "accent")
    v.ligne("dc", 672, 72, 412, "windows.svg", "Contrôleur de domaine", "signature SMB, mots de passe de 12 caractères", "bleu", 54)
    v.ligne("pc", 672, 142, 412, "windows.svg", "Poste du PDG", "Defender actif, macros et HTA bloqués", "bleu", 54)
    v.ligne("spl", 672, 298, 412, "splunk.svg", "Splunk", "2 034 événements en 24 h", "vert", 54)
    v.ligne("ale", 672, 368, 412, "loupe", "Alerte maison", "analyse toutes les 5 minutes", "vert", 54)
    v.lien("a", "kali.d", "pf.g", "rouge")
    v.lien("i", "pf.d", "648,121", "", mi=616)
    v.lien("m", "pf.b", "spl.g", "vert")
    v.lien("m2", "spl.b", "ale.h", "vert")
    v.lien("j", "860,216", "860,252", "", style="cible")
    v.devant.append('<g class="sch-x"><circle cx="250" cy="170" r="12"/><path d="M245.500 165.500l9 9M254.500 165.500l-9 9"/></g>')
    v.etiquette(556, 325, "syslog 5514/udp", "vert")
    v.texte(872, 239, "journaux et administration", "ts")
    v.parcours("defense", ["m", "m2"], [(1, 146, 312), (2, 441, 262), (3, 672, 368), (4, 1096, 234)], ["pf", "spl", "ale", "dc", "pc", "kali", "web"], "vert")
    return v


def iron_apres_haut():
    v = Vue("iron-b-h", 360, 712, "haut", "apres")
    v.zone(40, 254, 312, 184, "", ton="vert", style="cible")
    v.texte(110, 280, "Supervision", "zt vert")
    v.texte(110, 296, "10.0.30.0/24 · prévu", "zs")
    v.zone(40, 514, 312, 184, "", ton="bleu", style="cible")
    v.texte(110, 540, "Interne", "zt bleu")
    v.texte(110, 556, "10.0.20.0/24 · prévu", "zs")
    v.tuile("kali", 78, 42, "kali.svg", "", "", "eteinte")
    v.tuile("web", 230, 42, "retire", "", "", "eteinte")
    v.texte(116, 40, "Marcus", "tt")
    v.texte(116, 56, "bloqué", "ts")
    v.texte(268, 40, "Site web", "tt")
    v.texte(268, 56, "débranché", "ts")
    v.ligne("pf", 40, 140, 312, "pfsense.svg", "pfSense", "filtre et journalise", "accent", 54)
    v.puce(248, 153, 92, "snort.svg", "Snort IDS", "accent")
    v.ligne("spl", 110, 308, 230, "splunk.svg", "Splunk", "2 034 événements en 24 h", "vert", 54)
    v.ligne("ale", 110, 374, 230, "loupe", "Alerte maison", "toutes les 5 minutes", "vert", 54)
    v.ligne("dc", 110, 568, 230, "windows.svg", "Contrôleur AD", "SMB signé, audit", "bleu", 54)
    v.ligne("pc", 110, 634, 230, "windows.svg", "Poste du PDG", "macros et HTA bloqués", "bleu", 54)
    v.lien("a", "kali.b", "pf.h-118", "rouge")
    v.lien("m", "pf.b-118", "spl.g", "vert")
    v.lien("m2", "spl.b", "ale.h", "vert")
    v.lien("i", "pf.g", "dc.g", via=[(18, 167), (18, 595)])
    v.lien("i2", "pf.g", "pc.g", via=[(18, 167), (18, 661)])
    v.lien("j", "196,438", "196,514", "", style="cible")
    v.devant.append('<g class="sch-x"><circle cx="78" cy="104" r="12"/><path d="M73.500 99.500l9 9M82.500 99.500l-9 9"/></g>')
    v.texte(212, 480, "journaux, admin.", "ts")
    v.parcours("defense", ["m", "m2"], [(1, 258, 14), (2, 78, 224), (3, 110, 401), (4, 196, 476)], ["pf", "spl", "ale", "dc", "pc", "kali", "web"], "vert")
    return v


# =====================================================================
#  HomeLab
# =====================================================================
def homelab_large():
    v = Vue("hl-l", 1120, 726, "large")
    v.zone(12, 112, 1096, 510, "Proxmox VE 9.2", ton="accent", style="hote")
    v.texte(26, 151, "Ryzen 9 · 96 Go", "zs")
    v.zone(28, 272, 562, 238, "LAN · Services", "192.168.1.0/24", "accent", True)
    v.zone(610, 272, 482, 238, "Zone isolée · Cloud", "10.0.0.0/24", "bleu", True)
    v.zone(28, 534, 772, 74, "VLAN 70 · Stockage", "NFS hors pare-feu", "vert")

    v.ligne("nom", 28, 32, 196, "portable", "Hugo en déplacement", "client WireGuard", "vert")
    v.ligne("net", 300, 32, 150, "internet", "Internet", "")
    v.ligne("box", 520, 32, 190, "box", "Box du FAI", "NAT n°1")
    v.zone(780, 14, 328, 82)
    v.texte(794, 36, "Seules entrées ouvertes", "zt")
    v.texte(794, 58, "80/443 sites", "ts")
    v.texte(794, 78, "51820/udp VPN", "ts")
    v.texte(934, 58, "SIP/RTP téléphonie", "ts")
    v.texte(934, 78, "TURN visio", "ts")

    # pfSense, avec ses fonctions
    v.ligne("pf", 280, 144, 560, "pfsense.svg", "pfSense", "pare-feu · 121 règles", "rouge", 66)
    v.puce(512, 163, 96, "snort.svg", "Snort IPS", "rouge")
    v.puce(616, 163, 112, "bouclier", "pfBlockerNG", "rouge")
    v.puce(736, 163, 94, "loupe", "DNSSEC", "rouge")

    v.ligne("npm", 42, 312, 160, "nginx-proxy-manager.svg", "Reverse proxy", "CT 101 · TLS")
    v.ligne("wg", 230, 312, 160, "wireguard.svg", "VPN", "CT 101")
    v.ligne("kde", 418, 312, 160, "poste", "Bureau KDE", "CT 106")
    v.ligne("gra", 42, 380, 160, "grafana.svg", "Supervision", "CT 102")
    v.ligne("jel", 230, 380, 160, "jellyfin.svg", "Jellyfin", "CT 104")
    v.ligne("ast", 418, 380, 160, "asterisk.png", "Téléphonie IP", "VM 600")
    v.ligne("adm", 42, 448, 160, "debian.svg", "Poste d'admin", "CT 998")
    v.ligne("pbs", 230, 448, 160, "proxmox-backup-server.svg", "Sauvegardes", "CT 107 · PBS")

    v.ligne("nxt", 731, 312, 240, "nextcloud.svg", "Nextcloud", "CT 105", "bleu")
    v.ligne("cla", 624, 380, 142, "bouclier", "Antivirus", "ClamAV")
    v.ligne("red", 780, 380, 142, "redis.svg", "Redis", "cache")
    v.ligne("mdb", 936, 380, 142, "mariadb.svg", "MariaDB", "interne")
    v.ligne("tlk", 624, 448, 142, "visio", "Talk", "HPB · TURN")
    v.ligne("tab", 780, 448, 142, "crayon", "Tableau", "partagé")
    v.ligne("iso", 936, 448, 142, "cadenas", "Isolé", "ni LAN ni NAS", "bleu")

    v.ligne("hot", 520, 548, 262, "proxmox.svg", "Montages NFS de l'hôte", "vmbr999", "vert")
    v.ligne("hdd", 860, 548, 232, "disque", "Disque local 2 To", "2e copie des sauvegardes", "vert")
    v.ligne("buf", 420, 666, 200, "nas", "NAS Buffalo", "11,6 To · sauvegardes", "vert")
    v.ligne("med", 660, 666, 200, "nas", "NAS médias", "22 To", "vert")

    v.lien("a", "nom.d", "net.g", "vert", style="cible")
    v.lien("b", "net.d", "box.g")
    v.lien("c", "box.b", "pf.h+55")
    v.etiquette(615, 100, "10.255.255.0/24")
    v.lien("lan", "pf.g", "216,272", via=[(216, 177)])
    v.lien("clo", "pf.d", "851,272", via=[(851, 177)])
    v.bouts["clo"] = ["pf", "nxt"]
    v.lien("n1", "hot.b-131", "buf.h", "vert", via=[(520, 594)])
    v.lien("n2", "hot.b+109", "med.h", "vert")
    # Chemins internes, visibles avec leur flux
    v.lien("npm", "216,272", "npm.d", cache=True)
    v.lien("jel", "npm.d+12", "jel.g", cache=True, fleche=True)
    v.lien("nx", "851,272", "nxt.h", cache=True, fleche=True)
    v.lien("vpn", "216,272", "wg.g", cache=True)
    v.lien("prx", "wg.g+12", "npm.d+12", cache=True)
    v.lien("gra", "npm.b", "gra.h", cache=True, fleche=True)
    v.lien("bak1", "pbs.b", "hot.g", cache=True, fleche=True)
    v.lien("bak2", "hot.d", "hdd.g", cache=True, fleche=True)
    v.parcours("public", ["b", "c", "lan", "npm", "jel", "clo", "nx"],
               [(1, 485, 55), (2, 615, 128), (3, 42, 312), (4, 230, 380), (4, 731, 312)], [], "bleu")
    v.parcours("admin", ["a", "b", "c", "lan", "vpn", "prx", "gra"],
               [(1, 262, 55), (2, 615, 128), (3, 390, 312), (4, 42, 380)], [], "vert")
    v.parcours("sauvegarde", ["bak1", "n1", "bak2"],
               [(1, 390, 448), (2, 520, 634), (3, 822, 571)], [], "ambre")
    return v


def homelab_haut():
    v = Vue("hl-h", 360, 1178, "haut")
    v.zone(4, 160, 352, 920, ton="accent", style="hote")
    v.texte(20, 184, "Proxmox VE 9.2", "zt accent")
    v.texte(340, 184, "Ryzen 9 · 96 Go", "zs", "end")
    v.zone(20, 340, 308, 318, "LAN · Services", "192.168.1.0/24", "accent")
    v.zone(20, 678, 308, 236, "Zone isolée · Cloud", "10.0.0.0/24", "bleu")
    v.zone(20, 934, 308, 130, "Stockage", "NFS par le VLAN 70, hors pare-feu", "vert")

    v.ligne("nom", 4, 12, 166, "portable", "Hugo", "client WireGuard", "vert")
    v.ligne("net", 200, 12, 156, "internet", "Internet", "")
    v.ligne("box", 100, 86, 160, "box", "Box du FAI", "NAT n°1")
    v.ligne("pf", 20, 200, 308, "pfsense.svg", "pfSense", "pare-feu · 121 règles", "rouge", 54)
    v.puce(20, 268, 96, "snort.svg", "Snort IPS", "rouge")
    v.puce(122, 268, 112, "bouclier", "pfBlockerNG", "rouge")
    v.puce(240, 268, 88, "loupe", "DNSSEC", "rouge")

    g, d = 32, 184
    v.ligne("npm", g, 394, 132, "nginx-proxy-manager.svg", "Proxy web", "CT 101")
    v.ligne("wg", d, 394, 132, "wireguard.svg", "VPN", "CT 101")
    v.ligne("gra", g, 460, 132, "grafana.svg", "Supervision", "CT 102")
    v.ligne("jel", d, 460, 132, "jellyfin.svg", "Jellyfin", "CT 104")
    v.ligne("kde", g, 526, 132, "poste", "Bureau KDE", "CT 106")
    v.ligne("ast", d, 526, 132, "asterisk.png", "Téléphonie", "VM 600")
    v.ligne("pbs", g, 592, 132, "proxmox-backup-server.svg", "Sauvegarde", "CT 107")
    v.ligne("adm", d, 592, 132, "debian.svg", "Admin", "CT 998")

    v.ligne("nxt", g, 732, 284, "nextcloud.svg", "Nextcloud", "CT 105 · ni LAN ni NAS", "bleu")
    v.ligne("cla", g, 792, 132, "bouclier", "Antivirus", "ClamAV")
    v.ligne("red", d, 792, 132, "redis.svg", "Redis", "cache")
    v.ligne("tlk", g, 852, 132, "visio", "Talk", "visio")
    v.ligne("mdb", d, 852, 132, "mariadb.svg", "MariaDB", "interne")

    v.ligne("hot", g, 990, 132, "proxmox.svg", "Hôte", "NFS", "vert")
    v.ligne("hdd", d, 990, 132, "disque", "Disque", "2e copie", "vert")
    v.ligne("buf", 4, 1120, 170, "nas", "NAS Buffalo", "sauvegardes", "vert")
    v.ligne("med", 186, 1120, 170, "nas", "NAS médias", "22 To", "vert")

    v.lien("a", "nom.d", "net.g", "vert", style="cible")
    v.lien("b", "net.b", "box.h", mi=72)
    v.lien("c", "box.b", "pf.h+6")
    v.lien("lan", "174,296", "174,340")
    v.lien("clo", "pf.d", "328,755", via=[(342, 227), (342, 755)])
    v.bouts["clo"] = ["pf", "nxt"]
    v.lien("n1", "hot.b", "buf.h", "vert")
    v.lien("n2", "hot.b+20", "med.h", "vert", mi=1092)
    v.lien("npm", "174,340", "npm.d", cache=True)
    v.lien("jel", "npm.d+12", "jel.g", cache=True, fleche=True)
    v.lien("nx", "328,755", "nxt.d", cache=True, fleche=True)
    v.lien("vpn", "174,340", "wg.g", cache=True)
    v.lien("prx", "wg.g+12", "npm.d+12", cache=True)
    v.lien("gra", "npm.b", "gra.h", cache=True, fleche=True)
    v.lien("bak1", "pbs.g", "hot.g", via=[(12, 615), (12, 1013)], cache=True, fleche=True)
    v.lien("bak2", "hot.d", "hdd.g", cache=True, fleche=True)
    v.parcours("public", ["b", "c", "lan", "npm", "jel", "clo", "nx"],
               [(1, 226, 72), (2, 180, 146), (3, 32, 394), (4, 316, 460), (4, 32, 732)], [], "bleu")
    v.parcours("admin", ["a", "b", "c", "lan", "vpn", "prx", "gra"],
               [(1, 185, 35), (2, 180, 146), (3, 316, 394), (4, 32, 460)], [], "vert")
    v.parcours("sauvegarde", ["bak1", "n1", "bak2"],
               [(1, 32, 638), (2, 98, 1102), (3, 316, 1036)], [], "ambre")
    return v


# =====================================================================
#  Nerysia
# =====================================================================
def nerysia_large():
    v = Vue("ny-l", 1120, 560, "large")
    v.zone(248, 100, 604, 446, "Pterodactyl", "conteneurs Java 21", "accent", True, "hote")
    v.ligne("jou", 440, 18, 220, "joueur", "Joueur", "lanceur Nerysia", h=50)
    v.ligne("prx", 410, 138, 280, "aiguillage", "Proxy Velocity", "grades, TAB, sanctions", "rouge", 60)
    v.ligne("hub", 270, 268, 172, "monde", "Hub", "arène, mini-jeux", "accent", 56)
    v.ligne("fac", 464, 268, 172, "monde", "Faction", "raids, quêtes", "accent", 56)
    v.ligne("rp", 658, 268, 172, "monde", "RP", "PNJ, ligue", "accent", 56)
    v.ligne("red", 300, 434, 230, "redis.svg", "Redis", "messages signés HMAC", "vert", 60)
    v.ligne("mdb", 570, 434, 230, "mariadb.svg", "MariaDB", "joueurs, économie", "vert", 60)
    v.texte(550, 526, "un seul endroit à sauvegarder pour tout le réseau", "ts", "middle")

    v.ligne("git", 906, 138, 202, "depot", "GitHub", "news du lanceur", "", 60)
    v.ligne("sad", 906, 268, 202, "tableau", "Site admin", "Discord + 2FA", "bleu", 56)
    v.ligne("pub", 906, 434, 202, "site", "Site public", "nerysia.fr", "bleu", 60)

    v.ligne("ban", 12, 138, 182, "essai", "Banc de test", "3 serveurs", "", 60)
    v.ligne("dep", 12, 268, 182, "colis", "Dépôt", "test puis stable", "ambre", 56)

    v.lien("a", "jou.b", "prx.h")
    v.lien("b1", "prx.b", "hub.h")
    v.lien("b2", "prx.b", "fac.h")
    v.lien("b3", "prx.b", "rp.h")
    v.lien("r1", "hub.b", "red.h", "vert", mi=378)
    v.lien("r2", "fac.b", "red.h", "vert", mi=378)
    v.lien("r3", "rp.b", "red.h", "vert", mi=378)
    v.lien("m2", "fac.b", "mdb.h", "vert", mi=378)
    v.lien("s", "rp.d", "sad.g", "bleu", fleche=True)
    v.lien("p", "sad.b", "pub.h", "bleu", fleche=True)
    v.lien("g", "sad.h", "git.b", "", fleche=True)
    v.lien("n", "git.h", "jou.d", "", fleche=True)
    v.lien("t", "ban.b", "dep.h", "ambre", fleche=True)
    v.lien("d", "dep.d", "hub.g", "ambre", fleche=True)
    v.etiquette(550, 232, "liaison signée")
    v.etiquette(1007, 378, "liste blanche", "bleu")
    v.etiquette(103, 234, "publier.py", "ambre")
    v.parcours("joueur", ["a", "b2", "r2", "m2"], [(1, 550, 100), (2, 550, 252), (3, 550, 350)], ["prx", "hub", "rp"], "accent")
    v.parcours("message", ["r1", "-r2", "-r3"], [(1, 356, 350), (2, 300, 434), (3, 744, 350)], ["hub", "fac", "rp"], "vert")
    v.parcours("rapport", ["s", "p", "g", "n"], [(1, 868, 296), (2, 1007, 408), (3, 1007, 214), (4, 780, 43)], ["rp"], "bleu")
    v.parcours("publier", ["t", "d"], [(1, 12, 138), (2, 12, 268), (3, 232, 296)], ["hub", "fac", "rp"], "ambre")
    return v


def nerysia_haut():
    v = Vue("ny-h", 360, 926, "haut")
    v.zone(26, 86, 308, 520, "Pterodactyl", "conteneurs Java 21", "accent", True, "hote")
    v.ligne("jou", 80, 10, 200, "joueur", "Joueur", "lanceur Nerysia", h=50)
    v.ligne("prx", 60, 134, 240, "aiguillage", "Proxy Velocity", "grades, TAB, sanctions", "rouge", 56)
    v.ligne("hub", 100, 226, 216, "monde", "Hub", "arène, mini-jeux", "accent", 52)
    v.ligne("fac", 100, 290, 216, "monde", "Faction", "raids, quêtes", "accent", 52)
    v.ligne("rp", 100, 354, 216, "monde", "RP", "PNJ, ligue", "accent", 52)
    v.ligne("red", 60, 456, 256, "redis.svg", "Redis", "messages signés HMAC", "vert", 54)
    v.ligne("mdb", 60, 526, 256, "mariadb.svg", "MariaDB", "joueurs, économie", "vert", 54)
    v.ligne("sad", 60, 640, 240, "tableau", "Site admin", "Discord + 2FA", "bleu", 54)
    v.ligne("pub", 26, 730, 148, "site", "Site public", "nerysia.fr", "bleu", 54)
    v.ligne("git", 186, 730, 148, "depot", "GitHub", "news", "", 54)
    v.ligne("ban", 26, 856, 148, "essai", "Banc", "3 serveurs", "", 54)
    v.ligne("dep", 186, 856, 148, "colis", "Dépôt", "vérifié", "ambre", 54)

    v.lien("a", "jou.b", "prx.h")
    v.lien("b1", "80,190", "hub.g")
    v.lien("b2", "80,190", "fac.g")
    v.lien("b3", "80,190", "rp.g")
    for k in ("b1", "b2", "b3"):
        v.bouts[k].append("prx")
    v.lien("r1", "hub.d", "red.d", "vert", via=[(326, 252), (326, 483)])
    v.lien("r2", "fac.d", "red.d", "vert", via=[(326, 316), (326, 483)])
    v.lien("r3", "rp.d", "red.d", "vert", via=[(326, 380), (326, 483)])
    v.lien("m2", "rp.d", "mdb.d", "vert", via=[(326, 380), (326, 553)])
    v.lien("s", "rp.g+14", "sad.g", "bleu", via=[(44, 394), (44, 667)], fleche=True)
    v.lien("p", "sad.b-80", "pub.h", "bleu", fleche=True)
    v.lien("g", "sad.b+80", "git.h", "", fleche=True)
    v.lien("n", "git.d", "jou.d", "", via=[(348, 757), (348, 35)], fleche=True)
    v.lien("t", "ban.d", "dep.g", "ambre", fleche=True)
    v.lien("d", "ban.g", "hub.g+14", "ambre", via=[(12, 883), (12, 266)], cache=True)
    v.lien("d2", "dep.h", "hub.g+14", "ambre", via=[(260, 826), (12, 826), (12, 266)], fleche=True)
    v.parcours("joueur", ["a", "b2", "-r2", "m2"], [(1, 180, 98), (2, 80, 316), (3, 326, 420)], ["prx", "hub", "rp", "red"], "accent")
    v.parcours("message", ["r1", "-r2", "-r3"], [(1, 316, 238), (2, 60, 470), (3, 316, 340)], ["hub", "fac", "rp"], "vert")
    v.parcours("rapport", ["s", "p", "g", "n"], [(1, 44, 440), (2, 100, 712), (3, 260, 712), (4, 348, 620)], ["rp"], "bleu")
    v.parcours("publier", ["t", "d2"], [(1, 26, 860), (2, 334, 860), (3, 12, 700)], ["hub", "fac", "rp"], "ambre")
    return v


# =====================================================================
#  Contenu : boutons, étapes, descriptions
# =====================================================================
SCHEMAS = {
    "dmz": {
        "page": "index.html",
        "vues": [dmz_large, dmz_haut],
        "titre": "DMZ à trois niveaux",
        "desc": "Trois pare-feu pfSense en série séparent Internet du réseau interne. La DMZ publique (serveur web et WireGuard) est derrière le deuxième, "
                "la base de données et le LAN derrière le troisième. Un quatrième pfSense, PF-admin, relie le poste d'administration aux trois autres par un réseau séparé.",
        "ensemble": "Quatre pfSense sous Proxmox. Plus une machine est sensible, plus il y a de pare-feu devant elle.",
        "flux": [
            ("web", "Un visiteur ouvre le site", "bleu", [
                "Le visiteur ne voit qu'une adresse : celle de PF-externe.",
                "PF-externe redirige vers PF-interm, qui redirige vers la DMZ publique : deux NAT à la suite.",
                "Apache répond. C'est le seul serveur web exposé.",
                "Pour ses données, il traverse PF-interm puis PF-interne, qui n'ouvre que le port 3306 vers MariaDB.",
            ]),
            ("vpn", "Un salarié se connecte en VPN", "vert", [
                "Le client WireGuard chiffre tout et vise le port 51820.",
                "Le même double NAT mène au serveur VPN.",
                "WireGuard reconnaît la clé du client et lui donne une adresse en 10.7.0.x.",
                "Le client n'atteint que les adresses prévues, dont le serveur de fichiers.",
            ]),
            ("admin", "J'administre les pare-feu", "ambre", [
                "Le poste admin est seul avec Zabbix dans son réseau.",
                "PF-admin est l'unique passage vers les autres pare-feu.",
                "Chaque pfSense s'administre par une interface réservée. L'accès depuis le LAN est coupé.",
            ]),
        ],
    },
    "iron4software": {
        "page": "index.html",
        "vues": [iron_avant_large, iron_avant_haut, iron_apres_large, iron_apres_haut],
        "titre": {"avant": "Iron4Software pendant l'attaque", "apres": "Iron4Software après durcissement"},
        "desc": {
            "avant": "L'attaquant, côté Internet, atteint le serveur web à travers pfSense, ouvre un tunnel Chisel, explore l'Active Directory puis chiffre le poste du PDG. Splunk ne reçoit aucun événement.",
            "apres": "Le serveur web est débranché. pfSense et Snort envoient leurs journaux à Splunk, analysés toutes les cinq minutes. L'architecture prévue sépare le réseau interne et la supervision en deux segments.",
        },
        "flux": [
            ("attaque", "L'attaque, étape par étape", "rouge", [
                "Reconnaissance : un seul service exposé, le site web, dans une version datée.",
                "Un webshell sur le serveur web donne la main à l'attaquant.",
                "Un tunnel Chisel part de l'intérieur : le pare-feu ne protège plus le réseau.",
                "L'Active Directory se laisse en partie lire sans mot de passe.",
                "Un fichier piégé, déposé à la main pour l'exercice, ouvre une session sur le poste du PDG.",
                "Le ransomware pédagogique chiffre 29 fichiers. Splunk n'a rien vu.",
            ], "avant"),
            ("defense", "Après durcissement", "vert", [
                "Le serveur web est débranché : plus rien n'est exposé.",
                "pfSense et Snort envoient leurs journaux à Splunk, qui les reçoit vraiment cette fois.",
                "Mon alerte maison repère un balayage de 993 ports, sans licence payante.",
                "En pointillés, ce qui est prévu et pas encore déployé : deux réseaux séparés, pour qu'un poste piégé n'ouvre plus tout le reste.",
            ], "apres"),
        ],
    },
    "homelab": {
        "page": "homelab.html",
        "vues": [homelab_large, homelab_haut],
        "titre": "Architecture du HomeLab",
        "desc": "Internet et la box du FAI mènent à pfSense, virtualisé dans Proxmox VE. pfSense dessert le LAN des services et la zone isolée de Nextcloud. "
                "Le VLAN 70 relie l'hôte aux deux NAS. L'administration à distance passe par WireGuard.",
        "ensemble": "Un seul serveur physique. pfSense y sépare les services, le cloud exposé et le stockage.",
        "flux": [
            ("public", "Un visiteur ouvre un site", "bleu", [
                "La box redirige les ports 80 et 443 vers pfSense : premier NAT.",
                "pfSense filtre, et Snort bloque l'adresse des attaquants connus.",
                "Le reverse proxy est l'unique porte d'entrée des sites, en HTTPS.",
                "Il ouvre Jellyfin, ou Nextcloud qui reste seul dans sa zone.",
            ]),
            ("admin", "J'administre à distance", "vert", [
                "Mon PC se connecte en WireGuard, où que je sois.",
                "Seul le port 51820 est ouvert pour ça.",
                "Une fois dans le tunnel, je suis traité comme un poste du LAN.",
                "Les consoles s'ouvrent par le reverse proxy, qui les refuse à tout Internet.",
            ]),
            ("sauvegarde", "Chaque nuit, tout est sauvegardé", "ambre", [
                "01:00 : toutes les machines sont copiées vers Proxmox Backup Server.",
                "Les données partent sur le NAS Buffalo, par le réseau de stockage.",
                "04:00 : une deuxième copie est écrite sur le disque local. Une alerte arrive sur mon téléphone au moindre échec.",
            ]),
        ],
    },
    "nerysia": {
        "page": "nerysia.html",
        "vues": [nerysia_large, nerysia_haut],
        "titre": "Architecture du réseau Nerysia",
        "desc": "Le joueur passe par le lanceur puis par le proxy Velocity, qui répartit vers trois serveurs Fabric : Hub, Faction et RP. Les serveurs partagent un Redis signé et une base MariaDB. "
                "Un rapport signé part vers le site d'administration, qui alimente le site public et les news du lanceur. Les mises à jour passent par un banc de test puis un dépôt vérifié.",
        "ensemble": "Trois serveurs, un seul monde pour le joueur : le proxy l'aiguille, Redis et MariaDB gardent tout en commun.",
        "flux": [
            ("joueur", "Un joueur se connecte", "accent", [
                "Le lanceur vérifie le compte Microsoft, puis ouvre le jeu sur le proxy.",
                "Velocity le place sur un serveur, avec une liaison signée.",
                "Le serveur charge son profil : il retrouve son argent, ses quêtes et ses Pokémon partout.",
            ]),
            ("message", "Un message entre serveurs", "vert", [
                "Un joueur écrit sur le Hub : le serveur signe le message.",
                "Redis le distribue à tous les serveurs.",
                "Chacun vérifie la signature et l'heure. Passé 30 secondes, le message est refusé.",
            ]),
            ("rapport", "Du jeu vers les sites", "bleu", [
                "Toutes les 15 minutes, un serveur envoie un rapport signé au site admin.",
                "Le site public ne reçoit que des champs choisis un par un.",
                "Les news écrites par le staff partent sur GitHub.",
                "Le lanceur les affiche aux joueurs. Aucun site ne peut commander le jeu.",
            ]),
            ("publier", "Je publie une mise à jour", "ambre", [
                "Tout est d'abord essayé sur un banc identique au vrai réseau.",
                "Le dépôt garde deux canaux, test puis stable, avec l'empreinte de chaque fichier.",
                "Au démarrage, chaque conteneur vérifie ses fichiers avant de les installer.",
            ]),
        ],
    },
}


def phrase(t):
    """Texte de page : espace insécable avant la ponctuation double."""
    return re.sub(r" ([:;!?])", r"&nbsp;\1", escape(t, False))


def rendu(nom, s):
    vues = [f() for f in s["vues"]]
    choisir = lambda d, v: d[v.etat] if isinstance(d, dict) else d
    svgs = "\n".join(v.svg(choisir(s["titre"], v), choisir(s["desc"], v)) for v in vues)
    pictos = sorted({p for v in vues for p in re.findall(r'href="#sch-([\w-]+)"', "".join(v.devant))})
    sprite = "".join(f'<symbol id="sch-{p}" viewBox="0 0 24 24">{PICTOS[p]}</symbol>' for p in pictos)
    ens = s.get("ensemble")
    boutons, textes = [], []
    if ens:
        boutons.append('<button type="button" data-f="" aria-pressed="true">Vue d\'ensemble</button>')
        textes.append(f'<p class="sch-texte" data-f="">{phrase(ens)}</p>')
    for f in s["flux"]:
        id, titre, ton, etapes = f[:4]
        etat = f' data-etat="{f[4]}"' if len(f) > 4 else ""
        presse = "true" if not boutons else "false"
        boutons.append(f'<button type="button" class="{ton}" data-f="{id}"{etat} aria-pressed="{presse}">{phrase(titre)}</button>')
        lis = "".join(f"<li>{phrase(e)}</li>" for e in etapes)
        textes.append(f'<div class="sch-texte {ton}" data-f="{id}"><p>{phrase(titre)}</p><ol>{lis}</ol></div>')
    return (f'<figure class="sch" id="schema-{nom}">\n'
            f'<div class="sch-choix" role="group" aria-label="Choisir ce que montre le schéma" hidden>{"".join(boutons)}</div>\n'
            f'<svg class="sch-pictos" aria-hidden="true" focusable="false">{sprite}</svg>\n'
            f'<div class="sch-cadre">\n{svgs}\n</div>\n'
            f'<figcaption class="sch-textes" aria-live="polite">\n' + "\n".join(textes) + "\n</figcaption>\n</figure>")


def main():
    verifier = "--verifier" in sys.argv
    pages, perimes = {}, []
    for nom, s in SCHEMAS.items():
        p = RACINE / s["page"]
        t = pages.get(p) or p.read_text(encoding="utf-8")
        motif = re.compile(rf"(<!-- schema:{nom} -->\n).*?(<!-- /schema:{nom} -->)", re.S)
        if not motif.search(t):
            sys.exit(f"{s['page']} : emplacement « schema:{nom} » introuvable")
        neuf = motif.sub(lambda m: m[1] + rendu(nom, s) + "\n" + m[2], t)
        if neuf != t:
            perimes.append(nom)
        pages[p] = neuf
    if verifier:
        if perimes:
            sys.exit("Schémas pas à jour : " + ", ".join(perimes) + ". Lancer : python3 tools/schemas.py")
        print("Schémas : à jour.")
        return
    for p, t in pages.items():
        p.write_text(t, encoding="utf-8")
    print("Schémas écrits :", ", ".join(SCHEMAS))


if __name__ == "__main__":
    main()
