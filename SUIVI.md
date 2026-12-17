# Suivi du projet – où on en est (mis à jour le 17/12/2026)

> **À lire en reprenant le travail**, par Lou, Martin ou un Claude, après une pause ou quand la limite d'utilisation est atteinte. Le détail des règles est dans `BRIEF_AGENTS.md` ; l'état de chaque production dans `etat_projet.json`.

## Rendu : 7 janvier 2027

## Cadre (depuis le 17/12)
**Système territorial des sites à fossés autour de Malaza** (Mahitsy) : comment ces sites contrôlent l'eau et les rizières ; critères spectraux et morphologiques pour les repérer, classer et décrire leurs usages ; sites emboîtés ou uniques ; nombre de vallées rizicoles contrôlées. Malaza = site de référence. Changement décidé après l'avis du professeur (un site seul = « erreur grave »).

## Ce qui est FAIT (P1, Lou)
- **Malaza en détail** (zone de 3 × 3 km) :
  - images 2 saisons 2025, NDVI, MNDWI ; pas d'eau permanente visible à 10 m ;
  - classification v3 (rizière, tanety, bois, bâti/sol nu) : 66 %, Kappa 0,53 ;
  - **carte des rizières** (RF Sentinel-2, étiquettes règle de Xiao + radar) : 95 % justes sur 100 points au hasard, **175 ha [125 ; 237]** ; rizières en terrasses mal vues ;
  - signature NDVI 2017-2025 : enceinte plus verte que les collines en saison des pluies (+0,05 à +0,08), pas de bois permanent ;
  - forme : diamètre 105-108 m, fossé ≈ 6 m, **double enceinte** (anneau extérieur à 65-70 m du centre), fossé vers le sud-est ;
  - évolution 2010-2025 (11 photos Wayback) : champs qui avancent, arbres coupés ;
  - relief : replat ≈ 1 355 m, bas-fond 70 m plus bas à 300 m au sud.
- **Étape A du nouveau plan** : zone du système, **6 × 6 km** (`data/zone_systeme.geojson`, notebook `04_zone_systeme`), acceptée par le vérificateur.
- Organisation : sous-agents (`.claude/agents/`), exigence des 80 % de confiance mesurée, `BRIEF_AGENTS.md`, `etat_projet.json`.

## Ce qui RESTE (P1, Lou), dans l'ordre
1. **B – inventaire des sites** (sous-agent `detecteur-sites`) : candidats connus dans `data/sites_possibles.geojson` (site 2 à 1,2 km au sud, anneaux des vignettes 28 et 58). Lou confirme seulement les vignettes 0 et « ? ».
2. **G – rizières et eau sur 6 × 6 km** (sous-agent `rizieres-eau`, en parallèle de B) : tester aussi JRC Global Surface Water pour les plans d'eau / lacs artificiels.
3. **C – formes**, **D – spectre et usages**, **E – typologie**.
4. **F – livraison à Martin** (`data/sites_inventaire.gpkg` + mise à jour de `BINOME.md`).
5. **Rangement** (étape 8 de `PLAN_AMELIORATIONS.md`) puis **rédaction de la P1**.
- Abandonné faute de temps : TerrSet, Planet NICFI.
- Toujours en attente : images Pléiades (Alexis).

## Ce que doit faire MARTIN (P2 et P3)
- `git pull`, puis lire **`BINOME.md`, section 0** (changement de cadre). Donner `BINOME.md` à son Claude.
- **Dès maintenant**, sans attendre l'inventaire complet : écrire le code de la P2 avec Malaza et les candidats de `data/sites_possibles.geojson` ; commencer la P3 (classes et relations du système : site, enceinte, `emboîtéDans`, vallée, rizière, source, village ; `contrôle`, `domine`, `alimente`).
- **P2 = l'organisation territoriale** : répartition des sites (plus proche voisin, Ripley, DBSCAN), territoire de chaque site (zones d'influence, temps de marche), **nombre de vallées rizicoles contrôlées par chaque site**, sources probables tirées du relief, visibilité, comparaison avec le hasard.
- **Données à utiliser** : `data/rasters_p1/riziere_rf_optique_2022_2025.tif` (surface à citer : 175 ha [125 ; 237]) puis la version 6 × 6 km quand elle sera livrée ; MNT et pente ; cours d'eau OpenStreetMap.
- **Prévenir Lou** si un résultat de P2 dépend des rizières de versant (mal détectées).

## Pour tous
- Entraide demandée par le professeur : échanger les inventaires de sites avec les autres groupes (même format que `sites_inventaire.gpkg`, colonne `source`).
- Le professeur ne répondra à aucune question : **chaque choix doit être argumenté** dans le rendu.

## Reprendre le travail dans Claude Code (Lou)
```
conda activate gms
cd C:\Users\molll\Madagascar-Malaza
claude
```
Puis : « Fais `git pull`, lis `SUIVI.md` et `BRIEF_AGENTS.md`, et reprends à la première étape non faite. » **Avant de fermer** : « commit et push de tout, et mets `SUIVI.md` à jour ».
