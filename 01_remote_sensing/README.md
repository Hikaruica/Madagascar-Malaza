# P1 – Remote sensing : voir Malaza depuis l'espace

**Question :** que voit-on de Malaza et de son paysage depuis l'espace (eau, rizières, bois, enceinte) ?

## Avant de lancer les notebooks
- Environnement : `conda env create -f environment.yml` (à la racine du dépôt), puis `conda activate gms`.
- Projet Earth Engine : les notebooks utilisent le projet Google Cloud indiqué dans la variable d'environnement `EE_PROJECT`, et `madagascar-516817` (projet de Lou) si elle n'existe pas. **Martin** met son propre projet une seule fois, dans un terminal :
  ```
  conda env config vars set EE_PROJECT=nom-de-ton-projet -n gms
  ```
  puis il relance l'environnement (`conda deactivate`, `conda activate gms`) et Jupyter. Pour vérifier : `python -c "import os; print(os.environ.get('EE_PROJECT'))"`.

## Étapes
1. `01_composites_sentinel2.ipynb` : zone d'étude, composites Sentinel-2 saison sèche et saison humide, NDVI et MNDWI, MNT Copernicus GLO-30 (2024).
2. Masques eau et rizières (section 8 : seuils MNDWI, comparaison des saisons, chronologie de l'eau, crue du 25 mars 2025).
3. `02_echantillons_dynamic_world.ipynb` : points d'entraînement (70 %) et de validation (30 %) tirés dans les pixels sûrs de Dynamic World (saison sèche 2025), à 100 m les uns des autres → `data/entrainement_p1.gpkg`, `data/validation_p1.gpkg`, planche de vérification sur Esri World Imagery.
4. Classification Random Forest (version 3) en 4 classes : rizière, **tanety** (collines : herbe et cultures sèches, unité S3 de Gadal), bois, bâti/sol nu (l'eau a trop peu de pixels sûrs). Variables : bandes et indices des deux saisons seulement (ni altitude ni pente, pour que la P2 ne soit pas circulaire). Validation (matrice de confusion, précision globale, Kappa), surfaces, comparaison des versions 1 à 3 : section 10 de `01_composites_sentinel2.ipynb`, tableaux dans `resultats/` (fichiers `_v1`, `_v2` = versions précédentes). Exports Drive (dossier `malaza_p1`, EPSG:32738) : classification v3, masque eau/rizières, MNT, pente ; copies dans `data/rasters_p1/` (voir plus bas).
5. `02_signature_malaza.ipynb` : la signature du site lui-même. Profils en travers de l'enceinte (est et sud, 300 m : NDVI, MNDWI des deux saisons, altitude), NDVI mois par mois 2017-2025 dans l'enceinte et sur un anneau de tanety, vignettes Esri World Imagery Wayback (photos de 2010 à 2025), mesure automatique du diamètre de l'enceinte (≈ 105-108 m à l'axe du fossé) et de la largeur du fossé (≈ 6 m). Figures `profils_malaza.png`, `ndvi_mensuel_malaza.png`, `wayback_malaza.png`, `mesure_enceinte_malaza.png` ; tableaux dans `resultats/`.
5 bis. `03_rizieres_radar_ml.ipynb` : modèle dédié aux rizières. Radar Sentinel-1 (VH « en V » au repiquage), Sentinel-2 et règle d'inondation de Xiao, 2022-2025 ; 120 candidats et 130 points de contrôle vérifiés à l'œil ; **carte principale : Random Forest optique** (apprise sur les zones « sûres » de la règle, seuil par validation croisée sur blocs de 500 m), carte de comparaison : règle de Xiao ; modèle radar + optique en annexe (il recopiait les étiquettes). Sur 100 points tirés au hasard : précision globale 0,95, **surface de rizière corrigée 175 ha [125 ; 237]** (Olofsson et al., 2014 ; Stehman, 2014). Sorties : `data/rasters_p1/riziere_rf_optique_2022_2025.tif`, `riziere_xiao_2022_2025.tif`, tableaux `resultats/verification_*.csv`, `comparaison_cartes_100_points.csv`, `surface_rizieres_corrigee.csv`, figure `comparaison_rizieres_cartes.png`.
6. Un autre anneau possible, à environ 1,2 km au sud, est seulement **signalé** dans `data/sites_possibles.geojson` : l'étude porte uniquement sur Malaza. Les images Pléiades n'ont pas été reçues : le contour précis de l'enceinte n'est pas digitalisé, la mesure vient des photos Esri Wayback (étape 5).
7. Validation indépendante : vérification à l'œil des 20 points de la planche (colonne `correct` de `resultats/verification_20_points.csv`, **à remplir**). Option : quelques points de contrôle tirés des photos de terrain de Mahitsy (juin 2025).

## Rasters pour la P2 (Martin)
Les rasters exportés sont dans **`data/rasters_p1/`** (moins de 60 Ko chacun : exception dans `.gitignore` pour ce dossier seulement). Tous en **UTM 38S (EPSG:32738)**, sur l'emprise de la zone d'étude.

| Fichier | Pixel | Valeurs | No data |
| --- | --- | --- | --- |
| `classification_rf_v3_2025.tif` | 10 m | 0 bâti / sol nu, 1 bois, 2 rizière, 3 tanety | 255 |
| `masque_eau_rizieres_2025.tif` | 10 m | 0 autre, 1 eau, 2 rizière (MNDWI humide, seuil 0) | 255 |
| `MNT_altitude_GLO30_2024.tif` | 30 m | altitude (m) | −9999 |
| `pente_degres_GLO30_2024.tif` | 30 m | pente (degrés) | −9999 |
| `riziere_rf_optique_2022_2025.tif` | 10 m | 0 autre, 1 rizière (**carte principale**) | 255 |
| `probabilite_riziere_rf_optique_2022_2025.tif` | 10 m | probabilité de rizière (%) | 255 |
| `riziere_xiao_2022_2025.tif` | 10 m | 0 autre, 1 rizière (règle de Xiao, comparaison) | 255 |
| `riziere_rf_s1s2_2022_2025.tif` et sa probabilité | 10 m | annexe, à ne pas utiliser | 255 |

Légende des classes : `resultats/codes_classification_v3.csv`. Limites à garder en tête : voir `BINOME.md`, section 2.

## Rendu
Figures retenues pour la rédaction (les autres restent dans `figures/`) :
1. `classification_rf.png` : le paysage autour de Malaza (contexte) ;
2. `comparaison_masques_rizieres.png` : pourquoi l'eau ne suffit pas à 10 m ;
3. `planche_verification_validation.png` + `matrice_confusion_rf.png` : la validation ;
4. `wayback_malaza.png` : le site et son évolution 2010-2025 (figure principale) ;
5. `mesure_enceinte_malaza.png` : diamètre ≈ 106 m, fossé ≈ 6 m ;
6. `ndvi_mensuel_malaza.png` : l'enceinte plus verte que les tanety en saison des pluies seulement ;
7. option : le panneau altitude de `profils_malaza.png` (à coordonner avec la P2).

Limites : le MNDWI ne montre pas d'eau à 10 m ; les profils NDVI / MNDWI ne résolvent pas le fossé (6 m < pixel de 10 m) ; la classification (66 %, Kappa 0,53) est validée contre Dynamic World, pas sur le terrain.
