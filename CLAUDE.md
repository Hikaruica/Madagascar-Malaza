# Contexte du projet pour Claude

> **Pour travailler sur la P1, lis d'abord `BRIEF_AGENTS.md`** : il résume le sujet, les étapes, les règles et l'exigence de qualité, et évite de relire les longs fichiers.

## Qui et quoi
- Étudiante en Master 1 Géomatique (Aix-Marseille). Explications **en français, très simples**, comme à quelqu'un qui débute. Expliquer chaque cellule de code ajoutée.
- Dossier en binôme (P1 : Lou ; P2 et P3 : Martin – voir BINOME.md), rendu le 7 janvier 2027, en **3 parties notées séparément** (voir README.md).
- Zone : **l'ensemble des sites à fossés autour de Malaza** (secteur de Mahitsy). Malaza (centre de l'enceinte ≈ 18,7681° S – 47,3523° E) est le site de référence, étudié en détail. Changement de cadre le 17/12/2026 : ne jamais revenir à « Malaza seul ».
- Question : comment les sites à fossés autour de Malaza s'organisent-ils pour contrôler l'eau et les rizières ? Critères spectraux et morphologiques pour les repérer, classer, décrire leurs usages ; sites emboîtés ou uniques ; vallées contrôlées (modèle de Gadal, hypothèse 1 ; 3 et 4 en discussion).
- Plan de travail actuel : `01_remote_sensing/PLAN_SYSTEME_TERRITORIAL.md` (remplace les étapes 2 à 7 de `docs/PLAN_AMELIORATIONS.md`, dont les règles de décision restent valables).

## Conventions
- Projection de travail : **UTM 38S (EPSG:32738)** ; données d'entrée en WGS84 (EPSG:4326).
- Zone d'étude : `data/zone_malaza.geojson` (3 × 3 km, travail initial) ; zone élargie : `data/zone_systeme.geojson` (créée à l'étape A du plan).
- Saisons Sentinel-2 : sèche = juillet-septembre ; humide = janvier-mars.
- Python : environnement conda `gms` (geopandas, rasterio, matplotlib) ; Earth Engine via `earthengine-api` + `geemap`.
- Pas d'images lourdes dans le dépôt : uniquement code, petites données vectorielles, figures PNG.
- Le mémoire d'Accima est **cité** comme modèle de méthode, jamais recopié.
- Bibliographie en APA 7.

## Outils (skills) à utiliser et quand
| Moment | Skill |
| --- | --- |
| P1 : composites Sentinel-2, indices dans Earth Engine | `geomaster` |
| P1/P2 : n'importe quel traitement raster/vecteur en Python | `geomaster` |
| Repérer les liens entre concepts dans les documents (aide pour P3) | `graphify` |
| Vérifier que les références existent et soutiennent la phrase | `research-desk:citation-check` |
| Fiche de lecture d'un article (Gadal, Accima, Mille…) | `research-desk:research-litnote` |
| Relecture critique d'une partie avant rendu | `research-desk:paper-critique` |
| Écrire du code court, sans sur-ingénierie | `ponytail` |
| Relire un notebook avant commit | `ponytail-review` |
| Dernière relecture du style des textes rédigés | `humanizer` |

Rappeler l'outil utile au bon moment, sans l'imposer.
