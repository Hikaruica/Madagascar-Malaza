# Suivi du projet – où on en est (mis à jour le 18/12/2026)

> **À lire en reprenant le travail**, par Lou, Martin ou un Claude, après une pause ou quand la limite d'utilisation est atteinte. Le détail des règles est dans `BRIEF_AGENTS.md` ; l'état de chaque production dans `etat_projet.json`.

## ▶ REPRENDRE ICI (mis à jour le 18/12/2026, après la lecture croisée Mahitsy NW)
État : A et G **validées**. B : test Mahitsy NW **vérifié → verdict `bloque`** (le rappel passe, la précision non). **Il faut une décision de Lou.**

**À dire à Claude** : « Fais `git pull`, lis `SUIVI.md` (section REPRENDRE ICI) et `BRIEF_AGENTS.md`, puis reprends à l'étape 1 ci-dessous. »

**Résultats du 18/12** (script `01_remote_sensing/scripts/accord_lecteurs_mahitsy_nw.py`, CSV dans `resultats/`) :
- Lecture de Lou : `resultats/lecture_lou_mahitsy_nw.xlsx` (le `.csv` du même nom est resté **vide** : c'est le modèle). Lecture du vérificateur, à l'aveugle : `resultats/lecture_verificateur_mahitsy_nw.csv`. Tableau croisé : `comparaison_lectures_mahitsy_nw.csv`.
- **Kappa** Lou / vérificateur (IC bootstrap 95 %, 10 000 tirages, graine 0) : 4 codes, 61 candidats : **0,25 [0,00 ; 0,47]** (accord brut 66 %) ; « ? » exclus (n = 41) : **0,81 [0,46 ; 1,0]** (accord brut 95 %). Le désaccord vient presque tout des « ? » (21 désaccords, dont 19 avec un « ? »).
- **D repositionnés** (`data/d_repositionnes_mahitsy_nw.gpkg`) : M023 + M025 = un même anneau (≈ 45 m) en (749 748 ; 7 927 998), déjà sous le candidat M021, **pas dans la référence** (719 m de gadal_3) ; M039 → anneau boisé (≈ 75 m) à 30 m de **terrain_4 = site de référence** (retrouvé par M005) ; M044 (vérificateur seul) → anneau de M037, **pas dans la référence** (228 m de terrain_4) ; M017 (Lou seule) : pas d'anneau net à l'est, forme ronde pâle, non confirmé.
- → **2 sites probables hors de la référence de Gadal** (anneaux sous M021 et M037) : la référence n'est pas complète.
- **Précision** de la détection v1+v2 (réponses où Lou et le vérificateur sont d'accord, « ? » exclus, D = faux) : **13/50 = 0,26 [0,16 ; 0,40]** (les 11 candidats sur un site de référence comptés justes) ; sur les 61 hors référence seuls : 2/39 = 0,05 [0,01 ; 0,17]. **Sous 0,80.**
- **Rappel** : gadal_1 et terrain_1 = **le même site** → n = 8 ; v1 = 2/8 = 0,25 [0,07 ; 0,59] ; **v1+v2 = 7/8 = 0,875 [0,53 ; 0,98]** ≥ 0,80. Le hasard (72 points) ferait 0,34 ; atteindre 7/8 par hasard : p = 0,002.
- Pas de v3 sur la fenêtre (règle respectée). `verifier_etape_B()` : OK. Le commit 389d44c n'a rien changé au contenu des gpkg.

1. **Décision de Lou** sur B (plus aucune version permise) : par ex. détection automatique utilisée **seulement pour pré-trier**, puis lecture à l'œil obligatoire de chaque candidat (le rappel 0,875 justifie le pré-tri, la précision 0,26 interdit l'usage seul).
2. **Corrections demandées par le vérificateur** (avant de citer les chiffres) : n = 8 dans `mesures_validation_mahitsy_nw.csv` et dans le titre de `carte_validation_mahitsy_nw.png` (+ date de l'image 24/05/2025, étiquettes M031/M004 qui se chevauchent) ; fusion à 50 m aussi entre points de v2 (M002/M003, M028/M030, M055/M058) puis recompter ; écrire que tolérance, protocole et résultats sont arrivés dans le **même commit** (antériorité non prouvée) ; relancer le notebook 06 avec le cache et garder les sorties courtes ; harmoniser « gadal_1 » / « 3e site de Gadal » (cellule 32).
3. **Option (a), à faire ensuite** : planche à l'aveugle avec les 29 candidats à confirmer (17 « ? » : B004, B005, B011, B015, B019, B025, B028, B037, B038, B039, B043, B044, B046, B047, B050, B057, B058 ; 12 « 0 » : B002, B006, B009, B016, B022, B029, B030, B032, B033, B034, B040, B054) + **15 « 1 » tirés au hasard** (graine écrite) → lecture du vérificateur puis de Lou → taux d'accord entre lecteurs (Wilson).
4. Appliquer v1+v2 (si acceptée) à la zone 6 × 6 km, puis écrire **`data/sites_inventaire.gpkg`** (sites confirmés : id, x, y, source) ; `etat_projet.json` : `inventaire_sites` → valide.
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
   **Test Mahitsy NW : vérifié le 18/12, verdict `bloque` (chiffres à jour dans REPRENDRE ICI)** (`data/sites_reference_gadal_accima.gpkg`, `data/fenetre_test_mahitsy_nw.geojson`, `resultats/mesures_validation_mahitsy_nw.csv`, `validation_gadal_accima.csv`). Références : 3 sites de Gadal (coordonnées publiées ; le 1er aussi dans Accima 2025, p. 49) + 6 cercles rouges du document « MAHITSY NW 2025 », géoréférencés (erreur 26 à 62 m). Le mémoire d'Accima n'a pas d'autre site avec coordonnées. Résultats provisoires : v1 rappel 2/9 = 0,22 [0,06 ; 0,55] ; **v1+v2 rappel 8/9 = 0,89 [0,57 ; 0,98]** (Gadal 2/3, terrain 6/6), mais 72 candidats, précision contre la référence 0,15 [0,09 ; 0,25] (borne basse : la référence n'est pas complète). **À vérifier** : gadal_1 et terrain_1 sont à 94 m l'un de l'autre (peut-être le même site compté deux fois → n = 8) ; le hasard avec 72 candidats retrouverait déjà 0,35 ; tolérance fixée avant les résultats ? Puis le `verificateur` lit les 72 candidats.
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
