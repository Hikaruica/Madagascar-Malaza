# P1 – Remote sensing : voir Malaza depuis l'espace

**Question :** que voit-on de Malaza et de son paysage depuis l'espace (eau, rizières, bois, enceinte) ?

## Étapes
1. `01_composites_sentinel2.ipynb` : zone d'étude, composites Sentinel-2 saison sèche et saison humide, NDVI et MNDWI, MNT Copernicus GLO-30 (2024).
2. Masques eau et rizières (section 8 : seuils MNDWI, comparaison des saisons, chronologie de l'eau, crue du 25 mars 2025).
3. `02_echantillons_dynamic_world.ipynb` : points d'entraînement (70 %) et de validation (30 %) tirés dans les pixels sûrs de Dynamic World (saison sèche 2025), à 100 m les uns des autres → `data/entrainement_p1.gpkg`, `data/validation_p1.gpkg`, planche de vérification sur Esri World Imagery.
4. Classification Random Forest (version 3) en 4 classes : rizière, **tanety** (collines : herbe et cultures sèches, unité S3 de Gadal), bois, bâti/sol nu (l'eau a trop peu de pixels sûrs). Variables : bandes et indices des deux saisons seulement (ni altitude ni pente, pour que la P2 ne soit pas circulaire). Validation (matrice de confusion, précision globale, Kappa), surfaces, comparaison des versions 1 à 3 : section 10 de `01_composites_sentinel2.ipynb`, tableaux dans `resultats/` (fichiers `_v1`, `_v2` = versions précédentes). Exports Drive (dossier `malaza_p1`, EPSG:32738) : classification v3, masque eau/rizières, MNT, pente.
5. Contour du site (enceinte et fossé) digitalisé sur Pléiades ou fond satellite. Un second anneau possible est noté dans `data/sites_possibles.geojson` (à vérifier).
6. Validation indépendante : vérification à l'œil des 20 points de la planche, puis points de contrôle tirés des photos de terrain de Mahitsy (juin 2025).

## Rendu
Cartes NDVI/eau aux deux saisons, carte d'occupation du sol, contour du site, matrice de confusion, comparaison Sentinel-2 / Pléiades.
