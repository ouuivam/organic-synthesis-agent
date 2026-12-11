# Front-end Retrosyn — refonte v3

Seuls les templates, le CSS et le JavaScript ont été modifiés. Les fichiers Python
(`views.py`, `urls.py`, `jobs.py`, `plots.py`, `context.py`…) sont identiques à la version
précédente : routes, formulaires, variables de contexte et API (`/api/start/`, `/api/status/`) inchangés.

## Menu et correspondance avec les routes

| Entrée du menu   | Destination                  | Remarque |
|------------------|------------------------------|----------|
| Home             | `{% url 'home' %}` (`/`)     | ancienne page « Découvrir » ; `/about/` reste valide |
| Nouvelle analyse | `{% url 'analyze' %}`        | |
| Historique       | `{% url 'history' %}`        | |
| À propos         | `{% url 'home' %}#a-propos`  | section de la page Home |
| Contactez-nous   | `{% url 'home' %}#contact`   | section de la page Home |

**Seule modification du backend** : la page « Tableau de bord » a été supprimée. Dans `urls.py`,
la racine `""` pointe désormais vers la vue `about` (nom de route `home`) ; la vue `dashboard`
et le template `dashboard.html` ont été retirés. Les autres routes, vues, API et formulaires sont inchangés.

## Logo

`static/web/img/logo.png` (fond transparent, utilisé dans l'en-tête et le pied de page) et
`static/web/img/favicon.png`. Hauteur du logo : `.brand-logo` dans `style.css`.

## Contact

Le formulaire ne passe par aucun serveur : il ouvre la messagerie de l'utilisateur avec le
message prérempli. L'adresse se règle **à un seul endroit**, en haut de `templates/web/about.html` :

    {% with contact_email="contact@Retrosyn.com" %}

## Photographies

Elles proviennent de Pexels (licence libre, usage commercial autorisé) et sont déclarées une seule
fois, dans le bloc `:root` de `static/web/style.css`. Pour utiliser des fichiers locaux, déposez-les
dans `static/web/img/photos/` et remplacez l'URL, par exemple :
`--photo-hero:url("img/photos/hero.jpg");`. Le cadrage se règle avec les variables `--pos-*`.

| Variable        | Emplacement                 | Photo actuelle (Pexels) |
|-----------------|-----------------------------|-------------------------|
| `--photo-hero`  | Héros de la page Home       | 3735709 — chercheur utilisant une pipette |
| `--photo-t1`    | Volet « Molécule cible »    | 4299431 — verrerie de chimie sur paillasse |
| `--photo-t2`    | Volet « Voies de synthèse » | 3735706 — chimiste versant un liquide |
| `--photo-t3`    | Volet « Rapport »           | 207601 — technicienne rédigeant un compte rendu |
| `--photo-intro` | Section « La plateforme » (Home) | 3735769 — chercheur en blouse manipulant des échantillons |
| `--photo-analyze` | Bandeau de « Nouvelle analyse » | 3735712 — verrerie de laboratoire aux liquides colorés |
| `--photo-about` | Section « À propos »        | 3082451 — chercheuse tenant des flacons de liquide bleu |
| `--photo-cta`   | Fond du bandeau de pied de page | 248152 — verrerie et pots en gros plan |

Si une photo ne charge pas (hors ligne, lien retiré), un motif moléculaire discret s'affiche à la place.
Les structures moléculaires (bande de molécules, schéma du paracétamol, résultats) sont des
dessins vectoriels exacts (`static/web/mols/`, `static/web/img/`), non des photographies.

## Fichiers modifiés

- `static/web/style.css` : nouvelle charte (police Inter, blanc + bleu nuit + un accent turquoise, aucun dégradé).
- `static/web/site.js` : en-tête transparent puis plein au défilement, menu mobile, repérage de la section active, bande de molécules, formulaire de contact.
- `templates/web/base.html` (en-tête #0a2744, pied de page), `about.html` (Home), `analyze.html`, `history.html`, `result.html` ; `dashboard.html` supprimé.
- `templates/web/_example_strip.html` (nouveau) : bande de molécules de la page Home, générée depuis la bibliothèque existante (20 molécules, lien vers `?smiles=` prérempli).
- `static/web/analyze.js` : inchangé (identifiants et classes conservés).

Les polices Fraunces (`static/web/fonts/`) ne sont plus utilisées et peuvent être supprimées.
