# P1 – Remote sensing : les sites à fossés autour de Malaza, l'eau et les rizières

**Question :** quels critères spectraux et morphologiques permettent de repérer les sites à fossés autour de Malaza (zone de 6 × 6 km), de les classer et de décrire leurs usages, et où sont les rizières et l'eau qu'ils contrôlent ? Malaza est le site de référence, étudié en détail (notebooks 01 à 03).

## Avant de lancer les notebooks
- Environnement : `conda env create -f environment.yml` (à la racine du dépôt), puis `conda activate gms`.
- Projet Earth Engine : les notebooks utilisent le projet Google Cloud indiqué dans la variable d'environnement `EE_PROJECT`, et `madagascar-516817` (projet de Lou) si elle n'existe pas. **Martin** met son propre projet une seule fois, dans un terminal :
  ```
  conda env config vars set EE_PROJECT=nom-de-ton-projet -n gms
  ```
  puis il relance l'environnement (`conda deactivate`, `conda activate gms`) et Jupyter. Pour vérifier : `python -c "import os; print(os.environ.get('EE_PROJECT'))"`.

## Notebooks, dans l'ordre de lecture
| Notebook | Ce qu'il fait | Entrées | Sorties principales |
| --- | --- | --- | --- |
| `01_composites_sentinel2.ipynb` | Composites Sentinel-2 des saisons sèche et humide 2025 (NDVI, MNDWI), masques eau et rizières, chronologie de l'eau ; classification Random Forest v3 en 4 classes autour de Malaza (3 × 3 km). | `data/zone_malaza.geojson`, points du notebook 02 | `classification_rf.png`, `matrice_confusion_rf.png`, `data/rasters_p1/classification_rf_v3_2025.tif` |
| `02_echantillons_dynamic_world.ipynb` | Points d'entraînement et de validation tirés dans les pixels sûrs de Dynamic World (saison sèche 2025), à 100 m les uns des autres. | `data/zone_malaza.geojson` | `data/entrainement_p1.gpkg`, `data/validation_p1.gpkg`, `planche_verification_validation.png` |
| `02b_signature_malaza.ipynb` | Signature du site de référence : profils en travers de l'enceinte, NDVI mois par mois 2017-2025, photos Esri Wayback, diamètre (≈ 106 m à l'axe) et largeur du fossé (≈ 6 m). | `data/zone_malaza.geojson`, classification v3 | `profils_malaza.png`, `ndvi_mensuel_malaza.png`, `wayback_malaza.png`, `mesure_enceinte_malaza.png` |
| `03_rizieres_radar_ml.ipynb` | Carte des rizières autour de Malaza : radar Sentinel-1, règle de Xiao, Random Forest optique ; surface corrigée 175 ha [125 ; 237]. | Sentinel-1 et 2 (Earth Engine) | `data/rasters_p1/riziere_rf_optique_2022_2025.tif`, `comparaison_rizieres_cartes.png` |
| `04_zone_systeme.ipynb` | Zone du système : carré de 6 × 6 km centré sur Malaza. | centre de Malaza | `data/zone_systeme.geojson` |
| `05_rizieres_eau_systeme.ipynb` | Rizières et eau sur 6 × 6 km : 851 ha [732 ; 971] de rizières corrigés, précision 0,975 ; plans d'eau candidats. | `data/zone_systeme.geojson` | `carte_rizieres_eau_systeme.png`, `precision_cartes_rizieres_systeme.png`, `data/rasters_p1/*_systeme.tif` |
| `06_inventaire_sites.ipynb` | Détection des anneaux (Hough v1 et v2), test sur Mahitsy NW, planches de lecture à l'aveugle (pré-tri ; chaque site est confirmé à l'œil par deux lecteurs). | image Esri 1 m, sites de référence | `data/candidats_v1v2_systeme.gpkg`, `carte_validation_mahitsy_nw.png` |
| `07_criteres_typologie.ipynb` | Inventaire final (35 sites), forme (étape C), spectre et usage (D), lecture à l'œil, typologie sur la forme (E), robustesse à ± 20 % (H). Lance les scripts de `scripts/`. | lectures à l'aveugle (`resultats/`) | `data/sites_inventaire.gpkg`, `typologie_sites.png`, `planche_controle_sites_*.png` |

Code commun aux notebooks 01, 02 et 02b : `outils_p1.py` (connexion Earth Engine, masque des nuages, composites, indices, vignettes Esri et Wayback). Code des étapes B à H : `scripts/` (un script par étape, appelé par le notebook 07). Réglages : `../PARAMETRES.md`.

**Dossiers `annexes/`** (`figures/annexes/`, `resultats/annexes/`, `../data/annexes/`) : versions précédentes (`_v1`, `_v2`, `provisoire`) et planches de lecture déjà lues (`figures/annexes/planches_lecture/`). Elles servent à retracer le travail, pas à la rédaction.

## Rasters pour la P2 (Martin)
Les rasters exportés sont dans **`data/rasters_p1/`** (moins de 60 Ko chacun : exception dans `.gitignore` pour ce dossier seulement). Tous en **UTM 38S (EPSG:32738)**, sur la zone de 3 × 3 km autour de Malaza, sauf les fichiers `_systeme` (6 × 6 km).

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
| `riziere_rf_optique_systeme.tif` | 10 m | 0 autre, 1 rizière, **zone de 6 × 6 km** (notebook 05) | 255 |
| `probabilite_riziere_rf_optique_systeme.tif` | 10 m | probabilité de rizière (%), 6 × 6 km | 255 |
| `eau_permanente_systeme.tif` | 10 m | 0 = pas d'eau permanente (aucun pixel d'eau permanente à 10 m), 6 × 6 km | 255 |
| `MNT_altitude_GLO30_systeme.tif` | 30 m | altitude (m), 6 × 6 km | aucune |
| `*_v1.tif` | 10 m | versions précédentes (annexe) | 255 |

Légende des classes : `resultats/codes_classification_v3.csv`. Limites à garder en tête : voir `BINOME.md`, section 2.

## Rendu
Figures retenues pour la rédaction :
1. `carte_rizieres_eau_systeme.png` et `precision_cartes_rizieres_systeme.png` : rizières et eau sur 6 × 6 km ;
2. `carte_validation_mahitsy_nw.png` : test de la détection sur Mahitsy NW ;
3. `typologie_sites.png` : les deux groupes de sites (forme) ;
4. une planche de contrôle (`planche_controle_sites_*.png`) : exemple de sites simples, emboîtés et accolés ;
5. `wayback_malaza.png` et `mesure_enceinte_malaza.png` : le site de référence et son évolution ;
6. `ndvi_mensuel_malaza.png` : l'enceinte de Malaza plus verte que les tanety en saison des pluies ;
7. `classification_rf.png` et `matrice_confusion_rf.png` : le paysage autour de Malaza et sa validation (contexte).

Crédits à écrire sous les figures : Esri World Imagery et Wayback (Vantor/Maxar), Copernicus Sentinel-1 et 2 (ESA), Copernicus DEM GLO-30, Dynamic World (Google, World Resources Institute), Google Open Buildings.

Limites : la détection automatique seule ne suffit pas (rappel 0,66) : chaque site est confirmé à l'œil ; diamètre et usage automatiques sous 80 % (valeurs retenues à l'œil) ; le MNDWI ne montre pas d'eau à 10 m ; le groupe B (3 sites emboîtés) est une tendance. Chiffres à citer : `../SUIVI.md`.
