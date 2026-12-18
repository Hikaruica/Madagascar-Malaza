# Suivi du projet – où on en est (mis à jour le 18/12/2026)

> **À lire en reprenant le travail**, par Lou, Martin ou un Claude, après une pause ou quand la limite d'utilisation est atteinte. Le détail des règles est dans `BRIEF_AGENTS.md` ; l'état de chaque production dans `etat_projet.json`.

## ▶ REPRENDRE ICI (mis à jour le 18/12/2026, soir : corrections faites, option (a) et planches 6 × 6 km prêtes)
État : A et G **validées**. B **en cours** : la détection ne sert plus qu'à **pré-trier** (décision de Lou, 18/12) ; chaque candidat est confirmé à l'œil (vérificateur puis Lou). **C'est au tour de Lou de lire.**

**À dire à Claude** : « Fais `git pull`, lis `SUIVI.md` (section REPRENDRE ICI) et `BRIEF_AGENTS.md`, puis reprends à l'étape 1 ci-dessous. »

**Fichiers de Lou** : planches dans `01_remote_sensing/figures/`, tableaux à remplir dans `01_remote_sensing/resultats/`, tous nommés `1_LOU_…`, `2_LOU_…`, `3_LOU_…` (ordre de lecture). **Le vérificateur ne doit ouvrir aucun fichier `*LOU*` ni `lecture_lou*`** (à écrire dans chaque demande de lecture à l'aveugle).

**Décision de Lou (18/12)** : v1+v2 = pré-tri seulement ; chaque candidat confirmé à l'œil (lecture du vérificateur, puis de Lou ; codes 1 / D + direction / 0 / ?). Dans le rendu : **les deux kappas** (0,81 sans les « ? », 0,25 avec) et **les 2 sites hors de la référence de Gadal** (anneaux sous M021 et M037).

**Test Mahitsy NW, chiffres à citer** (notebook 06 parties 9-10, script `01_remote_sensing/scripts/accord_lecteurs_mahitsy_nw.py`, CSV dans `resultats/`) :
- Référence : **8 sites** (`gadal_1` = `terrain_1`, colonne `meme_site_que`). 72 candidats bruts → **69 après fusion à 50 m** (M003, M028, M055 absorbés ; identifiants inchangés, colonne `fusionne_dans`).
- **Rappel** v1+v2 = **7/8 = 0,875 [0,53 ; 0,98]** ; v1 seul 2/8 = 0,25 [0,07 ; 0,59]. Hasard (69 points) : 0,357 ; P(au moins 7/8 au hasard) = **0,004** (calculé dans le script).
- **Kappa** Lou / vérificateur (bootstrap, 10 000 tirages, graine 0) : 4 codes, n = 61 : **0,25 [0,00 ; 0,47]** ; « ? » exclus, n = 41 : **0,81 [0,46 ; 1,0]**. À recalculer quand M013/M014 seront lus (le script les ajoute tout seul).
- **Précision** (accord des deux lecteurs, « ? » exclus, D = faux, 9 candidats sur la référence comptés justes) : **11/48 = 0,23 [0,13 ; 0,37]** → sous 0,80, d'où le pré-tri. Elle compte des candidats, pas des sites (M018/M022 et M043/M048 : deux candidats sur un même site).
- **D repositionnés** (`data/d_repositionnes_mahitsy_nw.gpkg`) : M023+M025 → anneau sous M021 (hors référence) ; M039 → terrain_4 (référence) ; M044 → anneau sous M037 (hors référence) ; M017 → pas d'anneau net.
- Antériorité de la tolérance et du protocole **non prouvée** (même commit) et léger biais de sélection du choix v1+v2 : écrit dans le notebook, à redire dans le rendu.
- Corrections du vérificateur (point 2 d'avant) : **faites et contrôlées** (2e passage, 18/12 soir : `a_corriger` pour des détails, corrigés ensuite : chiffre périmé cellule 52, étiquettes de la carte, libellés du script, p calculé).

1. **Lou lit (à l'aveugle, sans ouvrir les lectures du vérificateur ni `cle_2_LOU_A_LIRE_option_a.csv`)** :
   - **M013, M014 : PAS ENCORE REMPLI** (le fichier Excel trouvé était vide) (planche `figures/1_LOU_A_LIRE_M013_M014_01.png`) → `resultats/1_LOU_A_REMPLIR_M013_M014.csv`. Puis relancer le script d'accord : kappas et précision définitifs.
   - **Option (a) : FAITE (18/12)** (script `scripts/accord_option_a.py`, `resultats/accord_option_a.csv`, `comparaison_option_a.csv`). Lou / vérificateur sur 44 vignettes : accord 23/44 = 0,52 [0,38 ; 0,66], **kappa 0,30 [0,14 ; 0,46]** ; « ? » exclus (n = 28) : accord 0,82 [0,64 ; 0,92], **kappa 0,65 [0,38 ; 0,92]**. Les « 1 » de l'agent confirmés par les deux lecteurs : **12/12 = 1,00 [0,76 ; 1,00]** (3 à trancher) ; « 0 » de l'agent : 8 confirmés, 4 à trancher, aucun devenu « 1 » ; « ? » de l'agent : 2 → 0, 1 → 1, 14 à trancher. **21 vignettes à trancher**, dont 5 vrais désaccords 1 contre 0 (B001, B043, B005, B039, B004 : tous issus du balayage ; Lou dit 0, le vérificateur 1). Lou est plus stricte : 25 « 0 » contre 10.
   - Reste : **trancher les 21** (à deux, sur un agrandissement), puis verdict final de chaque candidat B.
2. **Zone 6 × 6 km, v1+v2** (notebook 06 partie 12) : **491 candidats Z001…Z491** (`data/candidats_v1v2_systeme.gpkg`), **20 planches** `figures/3_LOU_APRES_VERIFICATEUR_zone_6x6_01..20.png` (identifiant seul). Double lecture : **vérificateur d'abord**, puis Lou (`resultats/3_LOU_APRES_VERIFICATEUR_zone_6x6.csv`). Malaza est retrouvé (candidat à 5 m).
   ⚠️ v1+v2 ne retrouve que **24 des 32 « 1 »** de la liste B à moins de 100 m ; les 8 manqués viennent tous du balayage à l'œil. **L'inventaire final = Z confirmés ∪ B confirmés** (sinon on perd des sites).
3. Écrire **`data/sites_inventaire.gpkg`** (sites confirmés par les deux lecteurs : id, x, y, source ; fusion à 50 m) avec la confiance mesurée (accord entre lecteurs) ; vérificateur ; `etat_projet.json` : `inventaire_sites` → valide.
5. **C – formes**, **D – spectre et usages** (C et D en parallèle), **E – typologie**, **H – robustesse**, puis **F – livraison à Martin**.
6. À chaque étape : vérificateur → commit + push → `etat_projet.json` → mise à jour de cette section.

**Décisions du 18/12 (Lou)** :
- **Zone : on garde le 6 × 6 km.** Mahitsy NW reste une zone test (validation de la détection), hors du système étudié.
- **Lecture de Lou** des 61 candidats hors référence de Mahitsy NW : tableau `01_remote_sensing/resultats/lecture_lou_mahitsy_nw.csv` (codes : `1` site sous la croix ; `D` site à côté, direction dans la colonne `direction` ; `0` pas de site ; `?` incertain). Ne pas lui montrer la lecture du vérificateur avant. Ensuite : chaque `D` repositionné sur le vrai anneau et comparé aux sites de référence, puis kappa Lou / vérificateur.
- **Étape H – Robustesse** ajoutée au plan (demandes de Gadal : paramètres documentés, sensibilité ±20 %, données non validées justifiées, dépôt complet), à faire après E et avant F.

**Ce que Lou peut faire seule** (facultatif) : trancher les 20 « ? » de G (colonne `correct_lou` de `01_remote_sensing/resultats/verification_120_points_systeme.csv`) et les plans d'eau n° 16, 18, 19, 22, 23.

**Sources Gadal / Accima** (hors dépôt, sur l'ordinateur de Lou) : `OneDrive\Documents\Dossier Madagascar\` → `Notes-documents-photos-Devoir-Master 1 GMS-2026\Juin-2025-Terrain\GADAL 20251210\` (`MAHITSY NW 2025.docx`, `Validations sites\Rapport préliminaire.xlsx`, photos géolocalisées dans `Photos validations sites\Mahitsy`) ; mémoire `Sanley ACCIMA-etu_M2_En_tr.pdf` (seule coordonnée de site : annexe 1, p. 49). `pymupdf` installé dans l'environnement `gms` pour lire les PDF.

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
