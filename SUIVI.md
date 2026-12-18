# Suivi du projet – où on en est (mis à jour le 18/12/2026)

> **À lire en reprenant le travail**, par Lou, Martin ou un Claude, après une pause ou quand la limite d'utilisation est atteinte. Le détail des règles est dans `BRIEF_AGENTS.md` ; l'état de chaque production dans `etat_projet.json`.

## ▶ REPRENDRE ICI (18/12/2026, nuit) – EN ATTENTE DE LA LECTURE DE LOU (étape 3, seul arrêt)
Objectif de Lou (18/12) : finir toute l'analyse de la P1 (pas la rédaction). Règle : une étape sous 80 % après 3 approches réellement différentes → `bloque` avec la meilleure valeur mesurée et la cause, puis on continue.

**À dire à Claude** : « Fais `git pull`, lis `SUIVI.md` (REPRENDRE ICI) et `BRIEF_AGENTS.md`. J'ai rempli `A_FAIRE_LOU/4_LOU_A_REMPLIR_zone_6x6.csv` : reprends au point 3. »

**Fichiers de Lou** : ce qu'elle doit faire MAINTENANT est seul dans le dossier **`A_FAIRE_LOU/`** (à la racine, avec `LISEZMOI.md`) ; ses lectures finies restent dans `01_remote_sensing/resultats/` (`1_LOU_…`, `2_LOU_…`, `lecture_lou_mahitsy_nw.xlsx`). **Le vérificateur ne doit ouvrir aucun fichier `*LOU*`, `lecture_lou*` ni `cle_*`, ni le dossier `A_FAIRE_LOU/`** (à écrire dans chaque demande de lecture à l'aveugle).

1. **Fin de l'option (a) : FAIT.** Règle de Lou sans arbitrage : confirmé = « 1 » des deux lecteurs ; possible = « 1 » d'un seul (à part, hors statistiques) ; sinon rejeté. `data/sites_inventaire_provisoire.gpkg` : couche `sites` = **13 confirmés** (dont Malaza B024), couche `a_part` = 11 possibles + 17 non relus (script `scripts/inventaire_provisoire.py`). `BINOME.md` section 0 bis : Martin peut commencer. Vérificateur : `a_corriger` (détails corrigés).
2. **Lecture du vérificateur (4 vérificateurs en parallèle) : FAIT.** 491 candidats Z (`resultats/lecture_verificateur_zone_6x6_part1..4.csv`) : **33 « 1 », 22 « D », 45 « ? », 391 « 0 »**. Les 17 B non relus (planche R, positifs seulement, sans leurres) : 17 « 1 » (`lecture_verificateur_b_non_relus.csv`).
   **C et D sur les 13 sites provisoires : en cours (vérificateur : `a_corriger`).**
   - C (`scripts/formes_sites.py`, `resultats/formes_sites_provisoire.csv`) : approche 1, deux dates (Esri 2025 / Wayback < 2017) : 8/13 = 0,62 [0,36 ; 0,82] ; approche 2, 36 rayons contre Hough (même image, peu indépendante) : 12/13 = 0,92 [0,67 ; 0,99] ; approche 3, diamètre retenu contre l'œil du vérificateur : 11/13 = 0,85 [0,58 ; 0,96] après correction du repli de B061 (optimiste : même lecture que celle qui a signalé le défaut). Nombre d'anneaux : l'automatique ne voit pas le 2e anneau de Malaza → **le nombre d'anneaux retenu sera celui lu à l'œil** (accord auto / œil 11/13). Date des photos Wayback : serveur de métadonnées Esri injoignable le 18/12 (limite écrite).
   - D (`scripts/spectre_usages.py`, `resultats/spectre_usages_provisoire.csv`) : indices aux deux saisons OK. Usage actuel automatique : v1 (classe modale Dynamic World, seuils 15/40/40 %) 6/13 = 0,46 ; v2 (Google Open Buildings + probabilités Dynamic World, classe majoritaire) 8/13 = 0,62. **Approche 3 prévue au point 4** : usage lu à l'œil sur l'image à 1 m par deux lecteurs indépendants, confiance = leur accord.
   - Planches de contrôle : `figures/planche_controle_sites_provisoire_01..03.png` ; lecture à l'œil : `resultats/controle_oeil_sites_provisoire.csv`.
3. **⏸ LECTURE DE LOU (en attente)** : `A_FAIRE_LOU/4_LOU_A_LIRE_01..07.png` (157 vignettes L001…L157, mélangées : 100 « 1/D/? » du vérificateur + 40 de ses « 0 » tirés au hasard, graine 20261220 + les 17 B non relus) → remplir `A_FAIRE_LOU/4_LOU_A_REMPLIR_zone_6x6.csv` (codes `1` / `D` + direction / `0` / `?`). Clé : `resultats/cle_planche_4_lou.csv` (ne pas l'ouvrir). Script : `scripts/planche_4_lou.py`.
   Ensuite (Claude) : kappa avec et sans « ? » ; taux de sites ratés dans les « 0 » du vérificateur (Wilson, sur les 40 tirés) ; D repositionnés ; règle confirmé / possible / rejeté.
4. Inventaire final `data/sites_inventaire.gpkg` = Z confirmés ∪ B confirmés, fusion à 50 m, source et confiance par site ; C et D pour tous ; lecture à l'œil (usage, anneaux, diamètre) par deux nouveaux lecteurs à l'aveugle.
5. E – typologie ; H – robustesse (`PARAMETRES.md` déjà rédigé, sensibilité ±20 % à faire) ; F – livraison à Martin.
6. Tableau récapitulatif des chiffres à citer + liste des étapes `bloque`.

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
- **Étape G – rizières et eau sur 6 × 6 km** (notebook `05_rizieres_eau_systeme`) : **acceptée par le vérificateur** (commit 3636aba). Rizières : 869,4 ha sur la carte, **851,2 ha [731,7 ; 970,8]** corrigés (Stehman) ; précision globale **0,975 [0,942 ; 1,0]** sur 100 points où le producteur et le vérificateur (lecture à l'aveugle) concordent. Eau permanente : 0 ha (confirmé par JRC, WorldCover, Dynamic World, OSM) ; 23 plans d'eau candidats (`data/plans_eau_candidats.gpkg`). Facultatif pour Lou : trancher les 20 « ? » (colonne `correct_lou`) et les plans d'eau n° 16, 18, 19, 22, 23.
- Organisation : sous-agents (`.claude/agents/`), exigence des 80 % de confiance mesurée, `BRIEF_AGENTS.md`, `etat_projet.json`.

## Ce qui RESTE (P1, Lou), dans l'ordre
1. **B – inventaire des sites** (sous-agent `detecteur-sites`, notebook `06_inventaire_sites`) : **produit mais pas fini**. 61 candidats dans `data/sites_candidats.gpkg` (32 « 1 », 17 « ? », 12 « 0 »), planches `planche_sites_candidats_aveugle_0N.png`. Détection automatique (Hough) : précision 1,0 [0,70 ; 1,0] mais rappel 0,28 [0,16 ; 0,45], sous les 80 %. Les anneaux de NDVI (Sentinel-2, 10 m) ne trouvent rien. Reste : Lou confirme les 0 et les « ? », une nouvelle approche pour le rappel, puis le `verificateur`, puis `data/sites_inventaire.gpkg`.
   Le vérificateur a rendu `bloque` pour la détection automatique (3 approches différentes, rappel 0,28) ; précision de la liste relue par lui : 0,91 [0,78 ; 0,97].
   **Décision de Lou (18/12)** : valider la détection automatique sur une **fenêtre de test Mahitsy NW** (hors zone, au nord-est), avec l'inventaire réel de Gadal et Accima ; seuil = valeur mesurée ≥ 0,80 (pas la borne basse), n = 9 ; une seule version supplémentaire ; ensuite reprendre (a) : planche à l'aveugle (29 à confirmer + 15 « 1 » au hasard) pour l'accord entre lecteurs.
   **Test Mahitsy NW : vérifié le 18/12 ; décision de Lou : détection = pré-tri, puis double lecture à l'œil (chiffres dans REPRENDRE ICI)** (`data/sites_reference_gadal_accima.gpkg`, `data/fenetre_test_mahitsy_nw.geojson`, `resultats/mesures_validation_mahitsy_nw.csv`, `validation_gadal_accima.csv`). Références : 3 sites de Gadal (coordonnées publiées ; le 1er aussi dans Accima 2025, p. 49) + 6 cercles rouges du document « MAHITSY NW 2025 », géoréférencés (erreur 26 à 62 m). Le mémoire d'Accima n'a pas d'autre site avec coordonnées. Résultats provisoires : v1 rappel 2/9 = 0,22 [0,06 ; 0,55] ; **v1+v2 rappel 8/9 = 0,89 [0,57 ; 0,98]** (Gadal 2/3, terrain 6/6), mais 72 candidats, précision contre la référence 0,15 [0,09 ; 0,25] (borne basse : la référence n'est pas complète). **À vérifier** : gadal_1 et terrain_1 sont à 94 m l'un de l'autre (peut-être le même site compté deux fois → n = 8) ; le hasard avec 72 candidats retrouverait déjà 0,35 ; tolérance fixée avant les résultats ? Puis le `verificateur` lit les 72 candidats.
2. **C – formes**, **D – spectre et usages**, **E – typologie**.
3. **F – livraison à Martin** (`data/sites_inventaire.gpkg` + mise à jour de `BINOME.md`).
4. **Rangement** (étape 8 de `PLAN_AMELIORATIONS.md`) puis **rédaction de la P1**.
- Abandonné faute de temps : TerrSet, Planet NICFI.
- Toujours en attente : images Pléiades (Alexis).

## Ce que doit faire MARTIN (P2 et P3)
- `git pull`, puis lire **`BINOME.md`, section 0** (changement de cadre). Donner `BINOME.md` à son Claude.
- **Dès maintenant**, sans attendre l'inventaire complet : écrire le code de la P2 avec Malaza et les candidats de `data/sites_possibles.geojson` ; commencer la P3 (classes et relations du système : site, enceinte, `emboîtéDans`, vallée, rizière, source, village ; `contrôle`, `domine`, `alimente`).
- **P2 = l'organisation territoriale** : répartition des sites (plus proche voisin, Ripley, DBSCAN), territoire de chaque site (zones d'influence, temps de marche), **nombre de vallées rizicoles contrôlées par chaque site**, sources probables tirées du relief, visibilité, comparaison avec le hasard.
- **Données à utiliser** : `data/rasters_p1/riziere_rf_optique_2022_2025.tif` (surface à citer : 175 ha [125 ; 237]) puis la version 6 × 6 km, désormais validée : `data/rasters_p1/riziere_rf_optique_systeme.tif` (surface à citer : 851 ha [732 ; 971]) ; MNT et pente ; cours d'eau OpenStreetMap.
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
