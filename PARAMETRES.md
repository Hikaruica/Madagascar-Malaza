# Paramètres de la P1 (étape H, demandes de Gadal)

Chaque réglage : valeur, justification, endroit du code où il est fixé. « Calibré » = réglé sur des données (validation croisée par blocs de 500 m) ; « fixé » = choisi par principe, sans regarder les résultats ; ces derniers sont testés à ±20 % dans `01_remote_sensing/resultats/sensibilite.csv`.

## Images et périodes
| Donnée | Valeur | Justification | Code |
| --- | --- | --- | --- |
| Projection de travail | UTM 38S (EPSG:32738) | zone à 47° E, 18° S | tous les scripts |
| Zone d'étude | 6 × 6 km autour de Malaza | étape A, acceptée par le vérificateur | `04_zone_systeme`, `data/zone_systeme.geojson` |
| Sentinel-2 (S2_SR_HARMONIZED) | 2022-07-01 → 2025-07-01, nuages < 60 %, masque SCL (classes 3, 8, 9, 10) | 3 saisons rizicoles complètes | `05_rizieres_eau_systeme` cellule 4 ; `scripts/spectre_usages.py` |
| Saisons | sèche = juillet-septembre ; humide = janvier-mars | convention du projet (CLAUDE.md) | `scripts/spectre_usages.py` |
| Sentinel-1 (S1_GRD, IW, VH/VV) | orbite relative 93 (86 images) | une seule géométrie de visée, la plus complète | `03` et `05`, cellule 2 |
| Fond haute résolution | Esri World Imagery, WorldView-3 du 24/05/2025 (0,31 m), rééchantillonné à 1 m | seule image récente < 1 m gratuite | `06_inventaire_sites` cellules 3-4 |
| Photo ancienne (étape C) | Esri Wayback, version 2017-03-15 (photo antérieure à mars 2017 ; date exacte inconnue : serveur de métadonnées Esri injoignable le 18/12/2026) | deuxième date pour la répétabilité | `scripts/formes_sites.py` (`WAYBACK_VERSION`) |
| MNT | Copernicus GLO-30 version 2024 (`COPERNICUS/DEM/GLO30_2024_1`), 30 m | MNT mondial le plus récent ; relief seulement pour décrire | `scripts/mnt_systeme.py` |
| Occupation du sol (étape D) | Dynamic World V1, probabilités moyennes 2025 ; Google Open Buildings v3 (polygones) | données réelles publiées | `scripts/spectre_usages.py` |

## Rizières (étape G)
| Réglage | Valeur | Type | Code |
| --- | --- | --- | --- |
| Règle de Xiao (étiquettes) | LSWI + 0,05 ≥ EVI (au moins 1 image inondée) | fixé (Xiao et al., 2005) | `05` cellule 4 |
| Random Forest | 200 arbres, mtry = racine du nombre de variables (défaut scikit-learn), graine 42 | fixé | `05` cellule 12 |
| Variables | 6 variables optiques (NDVI p10, p50, p90, amplitude, MNDWI max, différence NDVI) ; ni relief ni radar | règles 4 et 5 | `05` cellule 8 |
| Échantillon d'apprentissage | 3 000 pixels par classe | fixé | `05` cellule 12 |
| Seuil de probabilité | 0,50 (F1 maximal en validation croisée, 164 blocs de 500 m) | calibré | `05` cellule 20 |
| Validation | 120 points tirés au hasard par strate, 100 tranchés ; à plus de 50 m de l'apprentissage | règle 2 | `05` cellules 14-25 |

## Inventaire des sites (étape B)
| Réglage | Valeur | Type | Code |
| --- | --- | --- | --- |
| Hough v1 : rayons | 18 à 90 m, pas de 4 m | fixé (taille de Malaza ≈ 53 m) | `06` cellule 8 (`RAYONS_M`) |
| Hough v1 : secteurs | 16 secteurs, score = 4e plus mauvais (≥ 3/4 du cercle) | fixé | `06` cellule 8 |
| Hough v1 : anneaux témoins | ± 4 m, bande ± 1,5 px | fixé | `06` cellule 8 (`ECART`, `BANDE`) |
| Seuil v1 et v2 | a contrario, ε = 1 fausse alarme attendue ; modèle nul = blocs de 10 m mélangés, 3 tirages | fixé (principe) | `06` cellule 10 ; partie 12 pour v2 sur 6 × 6 km |
| Hough v2 | Hessienne σ = 1,5 px, traits tangents au cercle, mêmes rayons et secteurs | fixé | `06` cellule 21 |
| Union v1 + v2, fusion | 50 m (deux candidats à moins de 50 m = un seul site ; v1 prioritaire puis meilleur score) | fixé | `06` cellule 10 (`fusionner`) |
| Tolérance de correspondance (test Mahitsy NW) | erreur de position + rayon du site (63 à 105 m) | fixé ; antériorité non prouvée (même commit que les résultats) | `06` cellules 37-38 |
| Vignettes de lecture | 220 × 220 m | fixé (anneau ≤ 180 m + marge) | `06` cellule 23 |
| Règle de confirmation (Lou, 18/12) | confirmé = « 1 » des deux lecteurs ; possible = « 1 » d'un seul (hors statistiques) ; sinon rejeté | fixé | `scripts/inventaire_provisoire.py` |
| Règle des anneaux D (planche 4) | position = candidat + direction lue × distance du vérificateur (sinon sa médiane), recalée sur le maximum Hough v1 à ≤ 40 m ; même anneau à < 50 m ou même vignette et même direction | fixé | `scripts/accord_lecture_4.py` |
| Inventaire final, fusion | 50 m ; priorité B option (a) > B planche 4 > Z > D ; 2 doublons vus à l'œil (L154 = L110 ; D18 = B017) | fixé ; sensibilité 40 / 60 m dans `sensibilite.csv` | `scripts/inventaire_final.py` (`OEIL`) |
| Graines des tirages | option (a) 20261218 ; planche R 20261219 ; planche de Lou 20261220 ; bootstrap des kappas 0 | — | scripts correspondants |

## Formes (étape C) – `scripts/formes_sites.py`
| Réglage | Valeur | Justification |
| --- | --- | --- |
| Rayons de lecture | 36 rayons (10°), pas de 0,5 m, de 8 à 95 m | méthode de Malaza (notebook 02) étendue aux petits et grands sites |
| Creux du fossé | contraste ≥ 8 niveaux de gris avec les bords à 6-12 m | valeur du notebook 02 |
| Anneau | creux sur ≥ 40 % des rayons à ± 4 m ; anneaux séparés de ≥ 10 m | fixé |
| Centre | recherche à ± 20 m (± 40 m pour les anneaux D, position estimée ; si le centre a été placé à l'œil, colonne `position_centre = oeil` (D21), recherche ± 8 m pour trouver l'anneau mais **le centre placé à l'œil est gardé**, car le recentrage a suivi un autre anneau de 149 m), pas de 4 m, puis 3 recentrages sur le cercle ajusté | décalage des photos anciennes ≈ 10 m |
| Anneaux secondaires | arc continu ≥ 90° (9 rayons) au même rayon ± 4 m, à chaque date disponible | un fossé partiel compte, un creux isolé non |
| Valeurs retenues | diamètre = moyenne de 2 lecteurs à l'œil (bord extérieur du fossé ; l'automatique mesure l'axe, d'où Malaza 115 contre 105 m) ; usage en désaccord = indéterminé ; anneaux = minimum des 2 lecteurs (Malaza : 2, terrain) ; `forme_anneaux` : accolé seulement si les lecteurs 5 et 8 (à l'aveugle) le voient tous deux (B017, B028, Z134 ; même règle que l'inventaire), un site accolé a 1 anneau concentrique ; mesures automatiques dérivées (largeur, entrées, circularité, surface) vidées si l'automatique s'écarte de plus de 20 % de l'œil (13 sites : autre anneau mesuré) ; D21 lu par les lecteurs 6 et 7 ; l'automatique reste en colonne `diametre_auto_m` | l'automatique n'atteint pas 80 % (voir SUIVI) | `scripts/controle_oeil_sites.py` |
| Entrée | ≥ 2 rayons voisins (≥ 20°) sans creux sur l'anneau principal | fixé |
| Répétabilité | écart de diamètre ≤ 20 % | contrat de l'étape C |
| Position topographique | TPI (altitude − moyenne de 150 à 500 m) > +5 m : sommet ; < −5 m : bas de pente ou fond ; sinon replat (pente < 5°) ou versant | fixé |

## Spectre et usages (étape D) – `scripts/spectre_usages.py`

Zones mesurées (intérieur, anneau témoin) : rayon tiré du **diamètre à l'œil** (5e argument : `resultats/sites_criteres.csv`), sinon de l'automatique ; l'automatique prend parfois un autre anneau (D21 : 149 m contre 32 m).
| Réglage | Valeur | Justification |
| --- | --- | --- |
| Intérieur | disque de rayon max(R − largeur du fossé / 2, 15 m) | au moins 7 pixels Sentinel-2 |
| Fossé | anneau R ± 5 m | un pixel de 10 m |
| Témoin | anneau de même surface que l'intérieur, à partir de R + 20 m | même surface = même bruit |
| Usage automatique (v2) | habité si ≥ 1 bâtiment Open Buildings (confiance ≥ 0,70, seuil conseillé par Google) a son centre dans l'intérieur ; sinon classe majoritaire parmi arbres / cultures (+ sol nu + végétation inondée, ou rizière RF) / herbe (+ arbustes) | v1 (classe modale, seuils 15/40/40 %) abandonnée : 6/13 |
| Usage retenu | usage à l'œil si les 2 lecteurs sont d'accord (31/35), sinon « indéterminé » (décision de Lou, 19/12) | `scripts/controle_oeil_sites.py` |

## Typologie (étape E) – `scripts/typologie.py`
| Réglage | Valeur | Justification |
| --- | --- | --- |
| Variables (retenue) | log(diamètre), anneaux, largeur du fossé, entrées ; centrées-réduites | forme seule : le relief ne sert qu'à décrire les groupes (règle 4) ; l'usage actuel n'est pas un type |
| Variables (comparaison) | + TPI, log(1 + distance à la rizière), dénivelé (`typologie.py forme_relief`) | silhouette 0,42 contre 0,49 ; accord avec la retenue 1,00 |
| Noms des groupes | A, B (A = le plus nombreux) | pour ne pas confondre avec les types 1 et 2 de Gadal |
| Méthodes | CAH de Ward, k de 2 à 6 par silhouette ; k-means (20 graines, n_init 10) ; bootstrap 200 tirages (graine 0) ; CAH sans une variable | contrat E |

## Sensibilité (point 2) – `scripts/sensibilite.py`, `scripts/sensibilite_rizieres.py` → `resultats/sensibilite.csv`
Chaque réglage non calibré à −20 % et +20 % : seuils a contrario v1/v2 (valeur ×0,8 / ×1,2), fusion 40/60 m, tolérance de répétabilité 16/24 %, TPI ±4/±6 m, confiance des bâtiments 0,56/0,84, Xiao +0,04/+0,06, seuil de probabilité rizière 0,40/0,60.

## Données non validées (point 3 de Gadal)
- **Image Esri du 24/05/2025** : pas de validation de position indépendante. Contrôle indirect : Malaza est retrouvé à 5 m de ses coordonnées publiées ; les sites de Gadal de la fenêtre test sont retrouvés à 12-94 m (erreur de géoréférencement de leurs documents comprise). Conséquence : les positions sont données à ± 10-20 m.
- **Photos Wayback anciennes** : décalées d'environ 10 m (géoréférencement d'Esri). On ne compare donc pas des positions entre dates, seulement des diamètres (indépendants du décalage), après recentrage.
- **NDVI 2017-2025 (Malaza)** : séries Sentinel-2 non validées sur le terrain ; on ne commente que des écarts plus grands que la variation entre années (voir notebook 02).

## Recréer le cache `data/lourd/` (non suivi par Git)
1. `conda activate gms` ; compte Earth Engine (projet `madagascar-516817`, ou variable `EE_PROJECT`).
2. Lancer `01_remote_sensing/06_inventaire_sites.ipynb` en entier : il télécharge l'image Esri (`data/lourd/esri_world_imagery_2025-05-24_1m.tif`, ≈ 100 Mo, tuiles du zoom 17) et celle de la fenêtre test, puis calcule les scores Hough (`data/lourd/cache_b/*.npy`, ≈ 8 min chacun, 1 h en tout la première fois).
3. `spectre_usages.py` (variable `CONF_BAT`) écrit ses variantes de sensibilité dans `data/lourd/spectre_usages_conf*.csv`.
4. Les autres rasters légers sont dans Git (`data/rasters_p1/`) ; `scripts/mnt_systeme.py` recrée le MNT de la zone.

## Points 4 à 7 de Gadal
- **4. Modèle de référence naïf** : détection comparée au hasard (rappel 7/8 contre 0,357 attendu au hasard, P = 0,004, `resultats/precision_accord_mahitsy_nw.csv`) ; carte des rizières comparée à la règle de Xiao seule, à Dynamic World et à OSM (notebook 05, cellule 22) ; usage automatique comparé à l'œil (`resultats/controle_oeil_sites.csv`).
- **5. Erreurs contre changements réels** : aucune évolution des sites n'est chiffrée. Les écarts de diamètre entre 2017 et 2025 (`ecart_relatif_dates`) sont traités comme une erreur de mesure, pas comme un changement. Toute évolution décrite dans le rendu (champs, maisons) vient de la lecture à l'œil et doit être plus grande que le désaccord entre les deux lecteurs (usage : 4/35 sites).
- **6. Cohérence** : site = enceinte à fossé confirmée par deux lecteurs (règle de Lou) ; zone = `data/zone_systeme.geojson` (6 × 6 km, EPSG:32738) ; classes d'usage = habité / cultivé / boisé / abandonné en herbe, les mêmes dans P1, `BINOME.md` et l'inventaire.
- **7. Dépôt complet** : tous les scripts cités sont dans `01_remote_sensing/scripts/` ; le cache lourd se recrée comme ci-dessus.

## Relecture de D21 et stabilité du groupe B (19/12)
- **Valeurs manquantes** : la largeur du fossé et le nombre d'entrées sont vides pour 13 sites sur 35 (dont B018 et B031) ; pour la classification seulement, ils sont remplacés par la médiane des autres sites (dans le gpkg, ils restent vides). Contrôle : sans ces deux variables (diamètre + anneaux), le groupe B est le même (B018, B024, B031 ; silhouette 0,73 ; `sensibilite_groupe_b.csv`).
- **Emboîtement selon un 3e et un 4e lecteur** : lecteurs 5 et 8 d'accord 30/35 = 0,86 [0,71 ; 0,94], kappa 0,21 [−0,12 ; 0,65] : faible. Seul B018 est lu emboîté par les deux ; B031 (groupe B) est lu simple par le lecteur 8. L'emboîtement retenu reste celui des lecteurs 1 et 2 (minimum, kappa 0,72) ; le groupe B est donc une tendance, pas un type sûr.
- **Relecture à l'aveugle de D21** (`scripts/planche_d21.py`) : D21 mélangé à 7 leurres, tirés au hasard (graine 20261221) parmi les vignettes de la planche 4 lues « 0 » par les deux lecteurs. Limite : ces leurres sont des négatifs faciles ; ils contrôlent seulement que le lecteur ne dit pas « 1 » partout (7/7 lus « 0 »).
- **Variantes du groupe B** (`typologie.py`, `resultats/sensibilite_groupe_b.csv`) : anneaux au maximum des deux lecteurs au lieu du minimum ; diamètre automatique ; diamètre × 0,8 pour les seuls sites emboîtés et × 1,2 pour les seuls sites simples. Ces deux dernières variantes sont volontairement asymétriques : elles **rapprochent** les diamètres des deux groupes de 20 %, pour voir si B tient encore quand son critère principal (la taille) s'affaiblit. Résultat : B (B018, B024, B031) est inchangé avec le diamètre, mais passe à 16 sites (accord 0,63) si l'on compte les anneaux au maximum : **le groupe B dépend de la règle « minimum des deux lecteurs »**, à écrire comme une limite.
