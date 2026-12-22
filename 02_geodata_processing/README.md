# P2 – Geodata processing : l'organisation territoriale des sites à fossés autour de Malaza

*Martin – Master 1 GMS, Aix-Marseille Université – décembre 2026. Ce document se lit seul ; il sert de base à la rédaction de la P2.*

## Sujet et question

Sur les Hautes Terres de Madagascar, autour de Malaza (près de Mahitsy, à environ 30 km au nord-ouest d'Antananarivo), les collines portent des dizaines d'**anciens sites à fossés** : des villages fortifiés entourés d'un ou plusieurs fossés, occupés environ du XIIIe au XIXe siècle. La partie 1 (télédétection) en a inventorié **35, confirmés par deux lecteurs à l'aveugle**, sur une zone de 6 × 6 km centrée sur Malaza, et a cartographié les rizières (851 ha [732 ; 971]). Malaza (B024), une double enceinte de 115 m, est le site de référence.

**Question commune au dossier :** comment ces sites s'organisent-ils pour contrôler l'eau et les rizières ? Elle teste l'**hypothèse 1** du modèle de S. Gadal (programme CNRS MADINTER) : les sites « seigneuriaux » de hauteur (type 2) sont placés pour contrôler les sources et **une à trois vallées rizicoles**.

**Question de la P2 :** les sites sont-ils placés au hasard par rapport à l'eau, aux rizières et au relief, et forment-ils un système organisé (répartition, territoires, vallées contrôlées, intervisibilité) ?

## Données (toutes en UTM 38S, EPSG:32738)

| Donnée | Source | Usage |
| --- | --- | --- |
| 35 sites confirmés (+ 29 possibles, jamais dans les statistiques) | P1, `data/sites_inventaire.gpkg` | objets étudiés ; mesures au centre de l'anneau, comme en P1 |
| Rizières, 10 m | P1, `data/rasters_p1/riziere_rf_optique_systeme.tif` (Random Forest Sentinel-2 2022-2025, précision 0,975) | rizière vue, accessible, par vallée |
| MNT Copernicus GLO-30 (2024), 30 m | P1, `data/rasters_p1/MNT_altitude_GLO30_systeme.tif` (déborde de 600 m autour de la zone) | relief, écoulement, vue, temps de marche |
| Rivières et ruisseaux OSM | P1, `data/osm_rizieres_eau_systeme.gpkg` | contrôle du réseau calculé |

Il n'y a **pas d'eau permanente visible à 10 m** dans la zone (P1 : 0 ha, confirmé par JRC, WorldCover, Dynamic World et OSM) : l'eau est déduite du relief.

## Méthode (trois notebooks, à lancer dans l'ordre)

| Notebook | Ce qu'il fait | Choix principaux (justifiés dans le notebook) |
| --- | --- | --- |
| `01_couches_eau_vallees` | Vérifie qu'on retrouve les mesures de la P1 ; écoulement D8 (O'Callaghan & Mark, 1984) ; talwegs, **60 vallées dont 38 rizicoles** ; **172 sources probables** | talweg = 0,25 km² drainés (comparé à 0,05-1 km² et à OSM) ; vallée = talweg de sa tête à sa confluence avec un plus grand ; vallée rizicole ≥ 2 ha et source probable = tête de vallon de 5 ha (**choix de travail**, testés en sensibilité) |
| `02_sites_contre_hasard` | 14 mesures pour les 35 sites, comparées à **400 points au hasard sur toute la zone** et **279 sur les hauteurs** | vue depuis 8 points du rempart (MNT nu, œil à 1,6 m) ; marche selon Tobler (1993) ; « contrôler une vallée » = en voir au moins 0,5 ha **et** l'atteindre en 15 min ; test des médianes (9 999 tirages de 35 points avec remise), correction de Holm (1979) pour chaque famille de 14 tests |
| `03_organisation_territoriale` | Répartition (plus proche voisin, Ripley, DBSCAN), hiérarchie, **intervisibilité**, territoires en temps de marche, vallées contrôlées et **10 réglages testés**, unités S1-S4 de Gadal, tables pour la P3 | hasard sur les hauteurs comme référence ; Ripley avec correction de bord, enveloppes ponctuelles et test global (Baddeley et al., 2014) ; DBSCAN ε = 500 m (testé de 300 à 700 m) ; territoires ≤ 30 min ; **8 tests du système corrigés ensemble (Holm)** |

`outils_p2.py` contient le code commun : chargement, écoulement, vallées, visibilité, temps de marche, tirages. Chaque notebook se termine par une cellule de contrôle automatique, `verifier_etape_…`, qui affiche OK.

**Pourquoi deux hasards ?** 31 des 35 sites sont sur un sommet ou un replat. Comparés à des points pris n'importe où, ils sembleront forcément « au-dessus des vallées ». Le vrai test de l'hypothèse 1 est donc : *parmi les hauteurs, les sites choisissent-ils celles qui sont les mieux placées pour l'eau ?*

**Quelles hauteurs ?** On garde les sommets et les replats **au-dessus de leur voisinage** (TPI > 0) : une hauteur est un lieu plus haut que ce qui l'entoure. *Cette condition est une correction faite le 23/12/2026, après une première lecture des résultats* : la règle de la P1 classe aussi en « replat » des fonds de plaine plats (75 % des replats tirés au hasard avaient un TPI négatif et 63 % étaient dans la rizière). Elle n'écarte aucun site (les 6 sites sur replat ont un TPI de +2,3 à +4,6 m). Sur les 400 points tirés, 279 sont gardés, ce qui reste un tirage uniforme sur ces hauteurs. **Ce choix compte** : avec les fonds de plaine, les sites semblaient plus loin de la rizière que les hauteurs (p brute 0,013), ce qui n'était qu'un artefact (`resultats/sensibilite_definition_hauteurs.csv`).

## Résultats

### 1. Placement des sites (`figures/sites_contre_hasard.png`, `resultats/sites_contre_hasard.csv`)

| Mesure (médiane) | 35 sites [IC 95 %] | hasard zone | hasard hauteurs | p de Holm, zone / hauteurs |
| --- | --- | --- | --- | --- |
| TPI (m) | 9,6 [6,1 ; 14,1] | −1,1 | 11,0 | **0,02** / 1,00 |
| Distance à la rizière (m) | 91 [61 ; 130] | 47 | 81 | **0,02** / 1,00 |
| Dénivelé au-dessus de la source probable (m) | 21 [17 ; 29] | 7 | 22 | **0,02** / 1,00 |
| Altitude (m) | 1 288 | 1 273 | 1 285 | 0,14 / 1,00 |
| Distance à la source probable (m) | 218 | 212 | 234 | 1,00 / 1,00 |
| Rizière vue dans 1 km (ha) | 20 [13 ; 27] | 11 | 10 | 0,54 / 0,08 (p brute 0,006) |
| Rizière vue dans 2 km (ha) | 48 | 33 | 37 | 1,00 / 1,00 |
| Rizière à ≤ 15 min (ha) | 55 | 55 | 46 | 1,00 / 1,00 |
| Vallées rizicoles contrôlées | 3 | 2 | 2 | 1,00 / 1,00 (p brute 0,27) |

- **Contre toute la zone**, les sites sont en position dominante (TPI), au-dessus des sources probables et un peu à l'écart de la rizière : au-dessus des fonds, pas dedans.
- **Contre les hauteurs, aucun écart ne reste net après correction.** La seule tendance va dans le sens de l'hypothèse 1 : les sites voient deux fois plus de rizière à moins de 1 km (20 ha contre 10 ha ; p brute 0,006, p de Holm 0,08 ; Kolmogorov-Smirnov, ajouté après relecture : p de Holm 0,15). Elle n'est **pas établie**, et elle **n'apparaît qu'avec la définition corrigée des hauteurs** : avec les replats de fond, les hauteurs voient autant de rizière proche que les sites (19 ha contre 20 ha, p brute 0,85).
- 57 % des sites [41 ; 72] contrôlent une à trois vallées, contre 63 % des hauteurs [58 ; 69] (p = 0,47).
- Le seuil des sources (têtes de vallon de 2, 5 ou 10 ha) ne fait jamais apparaître de sites **nettement** plus proches des sources que les hauteurs (un peu plus proches en médiane à 5 et 10 ha, sans signification).
- **Malaza** est un poste de vue. Parmi les hauteurs au hasard, il est au 95e centile pour le TPI, au 98-99e pour l'éloignement et le dénivelé au-dessus de la rizière, et au 96e pour l'étendue de la vue. Il n'est qu'au 38e centile pour la rizière à moins de 15 min.

### 2. Organisation du système (`figures/repartition_sites.png`, `figures/territoires_vallees_controlees.png`, `resultats/tests_systeme_holm.csv`)

| Test du système | Sites | Hasard (hauteurs) | p brute |
| --- | --- | --- | --- |
| Plus proche voisin moyen (Clark-Evans R) | 495 m (R = 0,98) | 504 m | 0,83 (zone : 0,32) |
| Ripley L, test global | rien hors de l'enveloppe | — | 0,20 (zone : 0,06) |
| DBSCAN ε = 500 m : sites en groupes | 19/35 (5 groupes) | 29 % | 0,04 (0,07 à 0,60 pour les autres ε) |
| Distance d'un site simple au site emboîté le plus proche | 1 785 m | 1 753 m | 0,91 |
| Paires de sites de 1 à 3 km qui se voient | 40 % | 29 % [20 ; 41] | 0,04 (unilatéral) |
| Vallées rizicoles contrôlées par au moins un site | 34/38 (98 % de la rizière) | 32 [26 ; 36] | 0,31 (unilatéral) |

Corrigées ensemble (Holm, 8 tests), **aucune p n'est sous 0,05 : la plus petite vaut 0,32.** Ce sont des tendances.
- Les sites ne sont ni regroupés ni réguliers au-delà de ce que fait le relief, et les petits sites ne se rangent pas autour des grands (B031 appartient à un groupe DBSCAN ; Malaza et B018 sont isolés à 500 m).
- **Vue** : Malaza (21 sites vus à moins de 3 km) et B026 (20) sont les deux sites qui voient le plus d'autres sites, au-dessus de tous les points des hauteurs. Les sites semblent se voir entre eux un peu plus que le hasard, sans que ce soit établi.
- **Vallées** : dans 9 réglages sur 10, la médiane des sites dépasse d'une ou deux vallées celle des hauteurs, sans test significatif. Le chiffre d'un site seul dépend du réglage : Malaza contrôle de 0 vallée (10 min) à 7 vallées (20 min), 3 au réglage principal.
- **Territoires** (temps de marche ≤ 30 min) : 81 ha en médiane, dont 10 ha de rizière. Celui de Malaza ne contient que 3,4 ha de rizière : les rizières qu'il voit sont chez ses voisins (*hypothèse* d'un site qui surveille plutôt qu'il n'exploite).

### 3. Unités S1-S4 (`figures/unites_S1_S4.png`, `resultats/unites_S1_S4.csv`)

| Unité | Surface (ha) |
| --- | --- |
| S1, replat en hauteur | 720 |
| S2, pentes à ≤ 5 min (hypothèse) | 356 |
| S3, cultures sèches | 1 685 |
| S4, rizières | 838 |

**S2 dépend fortement du réglage** : de 113 à 661 ha entre 3 et 7 min. Seuls 2 sites (B051, D05) ont une source probable dans leur S1. Les têtes de vallon visibles à 30 m sont en bas de pente, et des sources de replat seraient trop petites pour ce MNT.

## Ce qu'on peut conclure

À cette échelle et avec ces données, **les sites occupent les hauteurs qui dominent un réseau dense de vallées rizicoles, mais on ne montre pas qu'ils choisissent les hauteurs les mieux placées pour l'eau.** Parmi les hauteurs, ils ne sont pas nettement plus près des sources probables ni de la rizière : on ne les distingue pas des autres hauteurs.

L'hypothèse 1 n'est pas réfutée pour autant : les sources réelles sont inconnues, le MNT est de 30 m, et l'eau et les forêts ont pu changer depuis l'occupation (hypothèse 3 de Gadal). Les tendances qui vont dans son sens, aucune établie, portent toutes sur la **vue** : plus de rizière visible à moins de 1 km (seulement avec la définition corrigée des hauteurs), plus d'autres sites visibles, Malaza au premier rang. C'est la piste à tester ensuite (MNT Pléiades, vérification de terrain, autres inventaires).

## Limites

- **MNT de 30 m nu** :
  - pas d'arbres ni de maisons, la vue est donc une vue « possible » ;
  - le chenal est mal placé dans les plaines plates (45-62 % d'OSM retrouvé à 60 m selon le seuil, mais 93 % à 250 m) ;
  - les sources de replat sont trop petites pour lui.
- **Sources probables** = têtes de vallon : un indice, pas une observation.
- **Marche** selon la pente seulement (ni chemins, ni rizières inondées) ; la loi de Tobler est rendue symétrique.
- **Rizières de terrasse** mal vues par la carte de la P1 : la rizière de versant est sous-estimée, ce qui touche surtout « rizière vue » et « vallées contrôlées ».
- **35 sites**, non indépendants :
  - les valeurs p sont indicatives ;
  - le groupe B (3 sites) est seulement décrit ;
  - la liste peut manquer des sites (P1 : jusqu'à 34 dans les « 0 » du vérificateur, borne haute).

## Refaire les calculs

```
conda activate gms
pip install pysheds scikit-image statsmodels nbclient   # en plus de l'environnement du dépôt
cd 02_geodata_processing
jupyter nbconvert --to notebook --execute --inplace 01_couches_eau_vallees.ipynb   # puis 02, puis 03
```

La première fois, le notebook 02 met environ 30 min (800 points). Le calcul reprend là où il s'est arrêté, et les résultats sont gardés dans `resultats/aleatoires_*.csv`. Les graines sont fixées.

## Fichiers produits

- `donnees/reseau_vallees.gpkg` : couches `talwegs`, `vallees`, `sources_probables`.
- `resultats/` : une table par analyse (CSV, un point ou un site par ligne).
  - Tables pour la P3 : `relations_sites_vallees.csv`, `territoires.csv`, `unites_S1_S4.csv`, `intervisibilite_sites.csv`, `sources_probables_territoires.csv`, `vallees_adjacentes.csv`.
- `figures/` : `carte_reseau_vallees.png`, `sites_contre_hasard.png`, `repartition_sites.png`, `territoires_vallees_controlees.png`, `unites_S1_S4.png`.

Références : voir `../REFERENCES.md`, sections « Méthodes » et « P2 ».
