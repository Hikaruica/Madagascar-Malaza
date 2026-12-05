# P1 – Remote sensing : voir Malaza depuis l'espace

**Question :** que voit-on de Malaza et de son paysage depuis l'espace (eau, rizières, bois, enceinte) ?

## Étapes
1. `01_composites_sentinel2.ipynb` : zone d'étude, composites Sentinel-2 saison sèche et saison humide, NDVI et MNDWI, MNT Copernicus.
2. Masques eau et rizières (seuils sur MNDWI / NDVI, comparaison des deux saisons).
3. Classification (Random Forest) en 5 classes : eau, rizière, culture sèche, bois, bâti/sol nu.
4. Contour du site (enceinte et fossé) digitalisé sur Pléiades ou fond satellite.
5. Validation : matrice de confusion avec des points de contrôle (photos de terrain de Mahitsy, juin 2025).

## Rendu
Cartes NDVI/eau aux deux saisons, carte d'occupation du sol, contour du site, matrice de confusion, comparaison Sentinel-2 / Pléiades.
