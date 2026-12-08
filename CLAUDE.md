# Contexte du projet pour Claude

## Qui et quoi
- Étudiante en Master 1 Géomatique (Aix-Marseille). Explications **en français, très simples**, comme à quelqu'un qui débute. Expliquer chaque cellule de code ajoutée.
- Dossier en binôme (P1 : Lou ; P2 et P3 : Martin – voir BINOME.md), rendu le 7 janvier 2027, en **3 parties notées séparément** (voir README.md).
- Zone : **exclusivement le site de Malaza** (près de Mahitsy, centre de l'enceinte ≈ 18,7681° S – 47,3523° E, repéré sur Sentinel-2 à ±15 m).
- Question : la position de Malaza s'explique-t-elle par le contrôle de l'eau et des rizières ? (modèle de Gadal, hypothèses 1 et 3).

## Conventions
- Projection de travail : **UTM 38S (EPSG:32738)** ; données d'entrée en WGS84 (EPSG:4326).
- Zone d'étude : `data/zone_malaza.geojson` (provisoire tant que le contour n'est pas vérifié).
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
