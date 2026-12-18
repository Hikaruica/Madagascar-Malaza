# Brief agents – à lire EN PREMIER (et souvent seul)

> Ce fichier résume tout. Lis-le à la place de README, BINOME et des plans. N'ouvre un autre fichier que pour un détail précis (la section de ton étape dans `01_remote_sensing/PLAN_SYSTEME_TERRITORIAL.md`, un notebook à réutiliser). Ne relis jamais un fichier déjà lu dans la session.

Avancement et reste à faire : `SUIVI.md`. **Mets `SUIVI.md` à jour à la fin de chaque étape.**

## Projet
Master 1 Géomatique, binôme, rendu le **7 janvier 2027**. P1 télédétection : Lou. P2 et P3 : Martin.
**Sujet :** le **système territorial des sites à fossés autour de Malaza** (Mahitsy, Madagascar). Malaza (18,7681° S – 47,3523° E) = site de référence, double enceinte de ≈ 106 m. **Jamais « Malaza seul ».**
**Question :** comment ces sites contrôlent-ils l'eau et les rizières ? Critères spectraux et morphologiques pour les repérer, classer et décrire leurs usages ; sites emboîtés ou uniques ; nombre de vallées rizicoles contrôlées (1 à 3).
Explications à Lou : **français, très simple**.

## Les étapes de la P1 (ordre)
| Étape | Qui | Produit principal |
| --- | --- | --- |
| A zone ≈ 6 × 6 km autour de Malaza, choix justifié | session principale | `data/zone_systeme.geojson` |
| B inventaire des sites (anneaux : Hough sur image haute résolution + anneau de NDVI ; balayage complet en vignettes) | `detecteur-sites` | `data/sites_candidats.gpkg`, planches |
| C formes : diamètres, nombre d'anneaux, fossé, circularité, entrées, position topographique | principale | colonnes de `data/sites_inventaire.gpkg` |
| D spectre (NDVI, NDMI, VH intérieur − témoin, 2 saisons) et usage actuel (habité, cultivé, boisé, abandonné) ; usage passé = hypothèses seulement | principale | colonnes de l'inventaire |
| E typologie (hiérarchique + k-means, silhouette) | principale | `resultats/typologie.csv` |
| G rizières et eau sur la zone élargie (méthode du notebook `03_rizieres_radar_ml`) | `rizieres-eau`, en parallèle | rasters `_systeme`, `data/plans_eau_candidats.gpkg` |
| H robustesse (demandes de Gadal) : `PARAMETRES.md`, sensibilité ±20 %, données non validées justifiées, dépôt complet | principale, après E | `PARAMETRES.md`, `resultats/sensibilite.csv` |
| F livraison à Martin + mise à jour de `BINOME.md` | principale | inventaire complet |

Zone : **6 × 6 km, on ne l'agrandit pas** ; Mahitsy NW = zone test seulement.

Chaque étape passe par le **`verificateur`** avant d'être finie. Le producteur ne se note jamais lui-même.

## Règles (non négociables)
1. Projection **EPSG:32738**. Pas de fichiers lourds dans Git (seulement code, petits vecteurs, PNG, rasters légers de `data/rasters_p1/`).
2. Les points vérifiés à l'œil servent **seulement** à la validation finale : jamais à l'apprentissage ni au réglage d'un seuil (et à plus de 50 m des points d'apprentissage).
3. Un seuil se règle par validation croisée sur **blocs spatiaux de 500 m**. Le choix entre modèles se fait par principe, puis sur un échantillon **tiré au hasard**.
4. **Pas de relief** (altitude, pente) comme variable de classification. Le relief peut **décrire** les sites.
5. **Pas de fuite d'étiquettes** : une variable qui définit les étiquettes (`n_inonde`, chute de VH) n'entre pas dans le modèle.
6. Toujours les **intervalles de confiance à 95 %** (Wilson ; surfaces corrigées selon Olofsson).
7. Planches : première lecture par l'agent, puis Lou confirme **seulement les 0 et les « ? »**. Les « ? » sont exclus.
8. Tout résultat point par point en CSV et GeoPackage. Code court (`ponytail`), explications longues pour Lou.
9. Fin d'étape : contrôles → commit + push → `etat_projet.json` mis à jour (dépendances touchées en `a_revalider`) → résumé court.

## Qualité : recommencer jusqu'à 80 % de confiance MESURÉE
- B : précision et rappel de la détection ≥ 0,80 · C : écart de mesure ≤ 20 % pour 80 % des sites · D : usage confirmé à l'œil pour 80 % des sites · E : mêmes groupes pour 80 % des sites quand on relance · G : borne basse de l'IC 95 % de la précision ≥ 0,80.
- Chaque nouveau tour essaie une approche **réellement différente** (méthode, donnée, seuil justifié).
- **Données réelles d'abord :** chercher et tester ce qui existe (JRC Global Surface Water, ESA WorldCover, Dynamic World, OpenStreetMap, Copernicus GLO-30, inventaires de Gadal, d'Accima et des autres groupes). **Si une donnée réelle fait mieux, la mettre à la place** (ancienne version gardée en `_vN`).
- **Rien d'inventé :** chaque chiffre traçable (fichier, cellule ou source réellement ouverte). Une valeur manquante est signalée, jamais estimée au jugé.
- **Figures :** titre, légende, échelle, nord, unités, sources et date, lisible imprimé, couleurs pour daltoniens.
- **80 % impossible** après 3 approches différentes : verdict `bloque`, avec la meilleure confiance (et son IC) et la cause. Jamais un 80 % inventé.

## Économie de tokens
- Lire seulement ce qui sert à la tâche en cours ; préférer `head`, `grep` ou une section ciblée à un fichier entier.
- Ne jamais afficher un notebook entier, un raster ou un grand CSV : résumer (dimensions, quelques lignes, statistiques).
- Sorties de cellules courtes ; pas d'images intégrées dans les notebooks (les PNG vont dans `figures/`).
- Résumés à Lou : 10 lignes au maximum, avec les chiffres clés.
