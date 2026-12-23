# Portfolio - Hugo LOUREIRO 🛡️💻

<div align="center">
  <img src="https://img.shields.io/badge/Status-V3%20Refonte%202026-success?style=for-the-badge&logo=dependabot&logoColor=white&color=00f3ff">
  <img src="https://img.shields.io/badge/Role-Cyber%20Security%20Engineer-blue?style=for-the-badge&logo=security&logoColor=white&color=0051ff">
  <img src="https://img.shields.io/badge/Stack-HTML5%20%2F%20CSS3%20%2F%20JS-orange?style=for-the-badge&logo=html5&logoColor=white&color=39ff14">
</div>

<br>

## 🌐 Présentation

Bienvenue sur la **V3 de mon Portfolio Personnel**.
Ce projet est une vitrine technique conçue pour refléter mon identité d'**Ingénieur Cybersécurité & Réseaux**. L'interface est volontairement sobre : un design sombre et lisible, pensé pour les recruteurs.

👉 **Version en ligne :** [hloureiro.fr](https://hloureiro.fr)

---

## 🎨 Design

Refonte de novembre 2026 : une direction **tech sobre et sombre**.

*   **Un seul accent** (teal `#3dd6b0`) sur un fond `#0b0d10`, sans néon ni effet décoratif.
*   **Typographie** : Geist pour le texte, Geist Mono réservée aux données (dates, versions, adresses, chiffres).
*   **Mouvement** : des micro-interactions discrètes (indicateur de section qui glisse dans le menu, halo qui suit la souris sur les cartes, compteurs qui s'animent, menu mobile en cascade, retour visuel au clic). Elles sont courtes, interruptibles, réservées à la souris quand il le faut, et toutes désactivées si l'utilisateur préfère réduire les animations.
*   **Accessibilité** : contraste vérifié, focus clavier visible, lien d'évitement, titres dans l'ordre, sélection et barres de défilement aux couleurs du site.
*   **Téléphone** : sur les pages détaillées, une barre de sections suit la lecture et chaque ligne de tableau devient une carte.

---

## 🚀 Fonctionnalités Clés

### 1. Hero Section Dynamique
Une introduction directe : qui je suis, ce que je cherche, mon CV, et une fiche résumée (diplôme, certifications, expérience, projets).

### 2. Timeline Interactive (Parcours)
Une visualisation claire et chronologique de mon parcours professionnel et académique :
*   **Diplôme** : Ingénieur Cybersécurité Bac+5 (Liora, ex-DataScientest × CyberUniversity), obtenu en 2026.
*   **Certifications** : ISO/IEC 27001 Lead Implementer (Bureau Veritas, 2026–2029), ISO/IEC 27001 Auditor (Liora), Stormshield CSNA, Cisco CCNA niveau 4 (Networking Academy).
*   **Historique** : De mes débuts en Bac Pro jusqu'à l'alternance chez MS Solutions (2022–2026).
*   **Statut** : en recherche d'emploi.

### 3. Showcase de Compétences
Une présentation structurée de mes expertises techniques :
*   **🛡️ Cybersécurité** : Pentesting, forensique, SIEM Splunk, IDS Snort, pfSense, ISO 27001/27005/27035.
*   **🌐 Réseaux** : Architecture Cisco/Juniper, VPNs, Routage dynamique.
*   **💻 Système & Scripting** : Administration Linux/Windows, PowerShell, Bash.

### 4. Projets
*   **Projets phares** : Iron4Software (mémoire d'ingénieur), Nerysia et le HomeLab, chacun avec sa couleur.
*   **Autres projets** : une sélection de dépôts publics, écrite directement dans la page (aucun appel à une API externe, ce qui permet une politique de sécurité du contenu stricte : tout est limité au site lui-même).

### 5. Schémas réseau interactifs
Iron4Software, le HomeLab et Nerysia ont chacun leur schéma, sur leur page détaillée, dessiné par `tools/schemas.py` (SVG écrit dans la page, une version pour ordinateur et une pour téléphone). Un clic sur un flux, par exemple « J'administre à distance », allume son chemin et détaille ses étapes. Pour modifier un schéma : éditer le script, puis `python3 tools/schemas.py`.

### 6. Pages détaillées
*   **`iron4software.html`** : le mémoire d'ingénieur (attaque heure par heure, détection avec Splunk et Snort, durcissement, risques, bilan).
*   **`homelab.html`** : le HomeLab Proxmox (architecture, DNS, sécurité, sauvegardes, supervision, incidents).
*   **`nerysia.html`** : Nerysia, réseau Minecraft multi-serveurs (proxy Velocity, Redis signé HMAC, site admin avec 2FA, site public, anti-triche, déploiement).

---

## 🛠️ Stack Technique

Ce portfolio est construit sans framework lourd pour garantir performance et maîtrise du code :

| Categorie | Technologies |
| :--- | :--- |
| **Front-End** | HTML5, CSS3 (Variables, Flexbox/Grid), Vanilla JavaScript (ES6+) |
| **Animation** | Transitions CSS, `IntersectionObserver` (menu, compteurs) |
| **Polices et icônes** | Geist, Geist Mono et un extrait de Font Awesome, hébergés avec le site (aucun service tiers) |
| **Hébergement** | OVH (Apache) derrière Cloudflare, en-têtes de sécurité dans `.htaccess` |
| **Déploiement** | GitHub Actions : chaque push sur `main` publie le site |

---

## 🏗️ Installation & Développement Local

Si vous souhaitez explorer le code source ou tester le projet localement :

1.  **Cloner le dépôt :**
    ```bash
    git clone https://github.com/Lightshadow02/Portfolio.git
    cd Portfolio
    ```

2.  **Lancer le projet :**
    ```bash
    python3 -m http.server 8000
    ```
    Puis ouvrir `http://localhost:8000` (ou utiliser l'extension « Live Server » de VS Code).

3.  **Ajouter une icône** : seules les icônes utilisées sont embarquées. Après en avoir ajouté une dans une page, régénérer la police avec `tools/icones.py` (mode d'emploi en tête du script). Le déploiement s'arrête si une icône manque.

*Aucune étape de build (npm install, webpack, etc.) n'est requise. Pure Vanilla.*

---

## 📞 Contact

*   **🌐 Linktree** : [linktr.ee/LOUREIROH](https://linktr.ee/LOUREIROH)
*   **👔 LinkedIn** : [Hugo Loureiro](https://www.linkedin.com/in/h-loureiro/)
*   **🐙 GitHub** : [@Lightshadow02](https://github.com/Lightshadow02)

---

<div align="center">
  <i>© 2026 Hugo Loureiro - Développé avec passion.</i>
</div>
