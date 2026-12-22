# P2 – Geodata processing : l'organisation territoriale des sites à fossés autour de Malaza

*Martin – Master 1 GMS, Aix-Marseille Université – décembre 2026. Ce document se lit seul ; il sert de base à la rédaction de la P2.*

## Sujet et question

Sur les Hautes Terres de Madagascar, autour de Malaza (près de Mahitsy, à environ 30 km au nord-ouest d'Antananarivo), les collines portent des dizaines d'**anciens sites à fossés** : des villages fortifiés entourés d'un ou plusieurs fossés, occupés du XIIIe au XIXe siècle environ. La partie 1 (télédétection) en a inventorié **35, confirmés par deux lecteurs à l'aveugle**, sur une zone de 6 × 6 km centrée sur Malaza, et a cartographié les rizières (851 ha [732 ; 971]). Malaza (B024), une double enceinte de 115 m, est le site de référence.

**Question commune au dossier :** comment ces sites s'organisent-ils pour contrôler l'eau et les rizières ? Elle teste l'**hypothèse 1** du modèle de S. Gadal (programme CNRS MADINTER) : les sites « seigneuriaux » de hauteur (type 2) sont placés pour contrôler les sources et **une à trois vallées rizicoles**.

**Question de la P2 :** les sites sont-ils placés au hasard par rapport à l'eau, aux rizières et au relief, et forment-ils un système organisé (répartition, territoires, vallées contrôlées, intervisibilité) ?

## Données (toutes en UTM 38S, EPSG:32738)

| Donnée | Source | Usage |
| --- | --- | --- |
| 35 sites confirmés (+ 29 possibles, jamais dans les statistiques) | P1, `data/sites_inventaire.gpkg` | objets étudiés ; mesures au centre de l'anneau, comme en P1 |
| Rizières, 10 m | P1, `data/rasters_p1/riziere_rf_optique_systeme.tif` (Random Forest Sentinel-2 2022-2025, précision 0,975) | rizière vue, accessible, par vallée |
| MNT Copernicus GLO-30 (2024), 30 m | P1, `data/rasters_p1/MNT_altitude_GLO30_systeme.tif` (déborde de 600 m autour de la zone) | relief, écoulement, vue, temps de marche |
| Rivières et ruisseaux OSM | P1, `data/osm_rizieres_eau_systeme.gpkg` | contrôle du réseau calculé |

Il n'y a **pas d'eau permanente visible à 10 m** dans la zone (P1 : 0 ha, confirmé par JRC, WorldCover, Dynamic World et OSM). L'eau est donc déduite du relief.

## Méthode (trois notebooks, à lancer dans l'ordre)

| Notebook | Ce qu'il fait | Choix principaux (justifiés dans le notebook) |
| --- | --- | --- |
| `01_couches_eau_vallees` | Vérifie qu'on retrouve les mesures de la P1 ; écoulement D8 (O'Callaghan & Mark, 1984) ; talwegs, **60 vallées dont 38 rizicoles** ; **172 sources probables** | talweg = 0,25 km² drainés (comparé à 0,05-1 km² et à OSM) ; vallée = talweg de sa tête à sa confluence avec un plus grand ; vallée rizicole ≥ 2 ha ; source probable = tête de vallon de 5 ha |
| `02_sites_contre_hasard` | 14 mesures pour les 35 sites, comparées à **400 points au hasard sur toute la zone** et **400 sur les hauteurs** | vue depuis 8 points du rempart (MNT nu, œil à 1,6 m) ; marche selon Tobler (1993) ; « contrôler une vallée » = en voir au moins 0,5 ha **et** l'atteindre en 15 min ; test des médianes (9 999 tirages de 35 points), correction de Holm (1979) |
| `03_organisation_territoriale` | Répartition (plus proche voisin, Ripley, DBSCAN), hiérarchie, **intervisibilité**, territoires en temps de marche, vallées contrôlées et **10 réglages testés**, unités S1-S4 de Gadal, tables pour la P3 | hasard sur les hauteurs comme référence ; Ripley avec correction de bord et test global (Baddeley et al., 2014) ; DBSCAN ε = 500 m (testé de 300 à 700 m) ; territoires ≤ 30 min |

`outils_p2.py` contient le code commun (chargement, écoulement, vallées, visibilité, temps de marche, tirages). Chaque notebook se termine par une cellule de contrôle automatique (`verifier_etape_…`) qui affiche OK.

**Pourquoi deux hasards ?** 31 des 35 sites sont sur un sommet ou un replat. Comparés à des points pris n'importe où, ils sembleront forcément « près des vallées vues d'en haut ». Le vrai test de l'hypothèse 1 est donc : *parmi les hauteurs, les sites choisissent-ils celles qui sont les mieux placées pour l'eau ?*

## Résultats

### 1. Placement des sites (`figures/sites_contre_hasard.png`, `resultats/sites_contre_hasard.csv`)

| Mesure (médiane) | 35 sites [IC 95 %] | hasard zone | hasard hauteurs | p corrigée zone / hauteurs |
| --- | --- | --- | --- | --- |
| TPI (m) | 9,6 [6,1 ; 14,1] | −1,1 | 7,6 | **0,02** / 1,00 |
| Distance à la rizière (m) | 91 [61 ; 130] | 47 | 50 | **0,02** / 0,17 |
| Dénivelé au-dessus de la source probable (m) | 21 [17 ; 29] | 7 | 16 | **0,02** / 1,00 |
| Altitude (m) | 1 288 | 1 273 | 1 276 | 0,14 / 0,72 |
| Distance à la source probable (m) | 218 | 212 | 224 | 1,00 / 1,00 |
| Rizière vue dans 2 km (ha) | 48 | 33 | 63 | 1,00 / 1,00 |
| Rizière à ≤ 15 min (ha) | 55 | 55 | 72 | 1,00 / 1,00 |
| Vallées rizicoles contrôlées | 3 | 2 | 3 | 1,00 / 1,00 |

- **Contre toute la zone**, les sites sont en position dominante (TPI), au-dessus des sources probables et un peu à l'écart de la rizière : au-dessus des fonds, pas dedans.
- **Contre les hauteurs, rien ne diffère.** Parmi les collines, les sites ne prennent pas celles qui sont plus près de l'eau ou des rizières.
- 57 % des sites [41 ; 72] contrôlent une à trois vallées, contre 47 % des hauteurs (p = 0,29). *Exploratoire* : aucun site ne contrôle zéro vallée, et 77 % en contrôlent une à quatre (56 % des hauteurs).
- **Malaza** est un poste de vue : 96e centile des hauteurs pour le TPI, 99e pour le dénivelé au-dessus de la rizière, 96e pour l'étendue de la vue, mais 27e pour la rizière à moins de 15 min.

### 2. Organisation du système (`figures/repartition_sites.png`, `figures/territoires_vallees_controlees.png`)

| Test du système | Sites | Hasard (hauteurs) | p |
| --- | --- | --- | --- |
| Plus proche voisin moyen (Clark-Evans R) | 495 m (R = 0,94) | 526 m | 0,58 |
| Ripley L, test global | léger regroupement à 1,5 km | — | 0,10 (zone : 0,06) |
| DBSCAN ε = 500 m : sites en groupes | 19/35 (5 groupes) | 28 % | 0,05 (0,13 à 0,53 pour les autres ε) |
| Distance d'un site simple au site emboîté le plus proche | 1 785 m | 2 046 m | 0,30 |
| Paires de sites de 1 à 3 km qui se voient | **40 %** | 28 % [18 ; 39] | **0,025** |
| Vallées rizicoles contrôlées par au moins un site | 34/38 (98 % de la rizière) | 31 [27 ; 36] | 0,19 |

Avec 8 tests sur le système, **aucune p corrigée (Holm) n'est sous 0,05** : ce sont des tendances.
- Les sites ne sont ni regroupés ni réguliers au-delà de ce que fait le relief, et les petits sites ne se rangent pas autour des grands.
- **Seul indice d'organisation propre aux sites : la vue.** Les sites se voient entre eux plus que le hasard ne le voudrait, et **Malaza voit 21 des 34 autres sites** à moins de 3 km, plus que tout point des hauteurs.
- **Territoires** (temps de marche ≤ 30 min) : 81 ha en médiane, dont 10 ha de rizière. Celui de Malaza ne contient que 3,4 ha de rizière, alors que Malaza contrôle 3 vallées : il surveille les rizières de ses voisins (*hypothèse*).
- **Sensibilité** (`resultats/sensibilite_vallees_controlees.csv`) : sur 10 réglages (talweg, temps, taille de vallée, part vue, hauteur de l'œil), sites et hauteurs restent semblables ; aucune conclusion ne change.

### 3. Unités S1-S4 (`figures/unites_S1_S4.png`, `resultats/unites_S1_S4.csv`)

S1 (replat en hauteur) 795 ha · S2 (pentes à ≤ 5 min, hypothèse) 348 ha · S3 (cultures sèches) 1 619 ha · S4 (rizières) 838 ha. **S2 dépend fortement du réglage** (110 à 643 ha entre 3 et 7 min). Seuls 2 sites ont une source probable dans leur S1 : les têtes de vallon visibles à 30 m sont en bas de pente, et des sources de replat ne peuvent pas être vues avec ce MNT.

## Ce qu'on peut conclure

À cette échelle et avec ces données, **les sites occupent les hauteurs qui dominent un réseau dense de vallées rizicoles, mais on ne montre pas qu'ils choisissent les hauteurs les mieux placées pour l'eau** : leur rapport à l'eau et aux vallées s'explique par la seule position en hauteur. L'hypothèse 1 n'est pas réfutée pour autant (sources réelles inconnues, MNT de 30 m, changements possibles de l'eau et des forêts depuis l'occupation, hypothèse 3 de Gadal). Le seul signe d'une organisation propre aux sites est un **réseau visuel**, dont Malaza est le centre : c'est la piste à tester ensuite (MNT Pléiades, vérification de terrain).

## Limites

- **MNT de 30 m nu** : pas d'arbres ni de maisons (vue « possible ») ; chenal mal placé dans les plaines plates (seulement 45 % d'OSM retrouvé à 60 m, mais 93 % à 250 m) ; les sources de replat sont trop petites pour lui.
- **Sources probables** = têtes de vallon : indice, pas observation.
- **Marche** selon la pente seulement (ni chemins, ni rizières inondées) ; loi de Tobler rendue symétrique.
- **Rizières de terrasse** mal vues par la carte de la P1 : la rizière de versant est sous-estimée ; cela touche surtout « rizière vue » et « vallées contrôlées ».
- **35 sites**, non indépendants : les valeurs p sont indicatives ; le groupe B (3 sites) n'est que décrit. La liste peut manquer des sites (P1 : jusqu'à 34 dans les « 0 » du vérificateur, borne haute).

## Refaire les calculs

```
conda activate gms
pip install pysheds scikit-image statsmodels nbclient   # en plus de l'environnement du dépôt
cd 02_geodata_processing
jupyter nbconvert --to notebook --execute --inplace 01_couches_eau_vallees.ipynb   # puis 02, puis 03
```
Le notebook 02 met environ 30 min la première fois (800 points ; calcul repris là où il s'arrête, résultats gardés dans `resultats/aleatoires_*.csv`). Graines fixées : mêmes résultats à chaque exécution.

## Fichiers produits

- `donnees/reseau_vallees.gpkg` : couches `talwegs`, `vallees`, `sources_probables` ;
- `resultats/` : une table par analyse (CSV, un point ou un site par ligne) ; tables pour la P3 : `relations_sites_vallees.csv`, `territoires.csv`, `unites_S1_S4.csv`, `intervisibilite_sites.csv`, `sources_probables_territoires.csv`, `vallees_adjacentes.csv` ;
- `figures/` : `carte_reseau_vallees.png`, `sites_contre_hasard.png`, `repartition_sites.png`, `territoires_vallees_controlees.png`, `unites_S1_S4.png`.

Références : voir `../REFERENCES.md`, sections « Méthodes » et « P2 ».
