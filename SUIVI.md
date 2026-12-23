# Suivi du projet – où on en est (mis à jour le 23/12/2026)

> **À lire en reprenant le travail**, par Lou, Martin ou un Claude, après une pause ou quand la limite d'utilisation est atteinte. Le détail des règles est dans `BRIEF_AGENTS.md` ; l'état de chaque production dans `etat_projet.json`.

## ▶ P2 ET P3 (MARTIN) – FAITES LE 22-23/12/2026, VALIDÉES PAR LE VÉRIFICATEUR (3e contrôle) – reste : rédaction
**À dire à Claude** : « Fais `git pull`, lis `SUIVI.md` et les README de `02_geodata_processing/` et `03_geographic_knowledge/`. »

**P2 – organisation territoriale** (`02_geodata_processing/`, 3 notebooks exécutés, contrôles automatiques OK, revus après le vérificateur du 23/12) :
1. `01_couches_eau_vallees` : mesures de la P1 retrouvées (écart ≤ 0,5 m) ; réseau d'eau tiré du MNT (D8, seuil 0,25 km², comparé à OSM) ; 60 vallées dont 38 rizicoles ; 172 sources probables (têtes de vallon de 5 ha).
2. `02_sites_contre_hasard` : 35 sites contre 400 points au hasard sur la zone et 279 sur les hauteurs (sommets et replats à TPI > 0 ; les replats de fond de plaine de la règle P1 sont écartés). Contre la zone : sites en position dominante (TPI 9,6 m contre −1,1 m, p de Holm 0,02). **Contre les hauteurs : aucun écart net après correction** ; seule tendance : plus de rizière vue à moins de 1 km (20 contre 10 ha, p brute 0,006, Holm 0,08), qui n'apparaît qu'avec la définition corrigée des hauteurs (adoptée après une première lecture des résultats ; avec les replats de fond : 20 contre 19 ha, p 0,85).
3. `03_organisation_territoriale` : 8 tests du système, aucun sous 0,05 après Holm (plus petite p corrigée 0,32) ; pas de hiérarchie autour des sites emboîtés ; Malaza (21) et B026 (20) voient le plus d'autres sites ; 34/38 vallées rizicoles contrôlées (hasard : 32 [26 ; 36]) ; Malaza contrôle de 0 à 7 vallées selon le réglage (3 au principal) ; territoires en temps de marche ; S1-S4.

**P3 – ontologie** (`03_geographic_knowledge/`) : schéma Turtle (37 classes, 20 relations, 22 attributs, 3 points de vue de Gadal), graphe rempli depuis la P1 et la P2 (4 427 triplets), raisonnement OWL 2 RL (environ 6 800 triplets déduits, aucun triplet d'erreur, auto-test de cohérence), 6 requêtes SPARQL, schéma PNG. 31 sites sur 35 sont « seigneuriaux possibles » : le critère du type 2 trie peu.

**Pour Lou** : la règle de position de la P1 classe en « replat » des fonds de plaine plats (TPI ≤ 0) ; la P2 les écarte des hauteurs (`outils_p2.masque_hauteurs`). Les 6 sites sur replat ne sont pas concernés (TPI de +2,3 à +4,6 m). La P2 n'a **pas** de résultat qui dépend fortement des rizières de versant (comparaison sites / hasard stable sur 10 réglages) ; mais « rizière vue » et « vallées contrôlées » sous-estiment la rizière de terrasse (limite écrite). Chiffres de la P1 utilisés : `data/sites_inventaire.gpkg` (35 sites), `riziere_rf_optique_systeme.tif`, `MNT_altitude_GLO30_systeme.tif`.

**Rédaction (23/12)** : P2 et P3 rédigées (introduction, données, méthodes, résultats avec figures, discussion, conclusion, références APA 7) dans deux documents Claude de Martin, exportables en Word ou PDF. Les références P3 (OWL 2 Profiles, SPARQL 1.1, GeoSPARQL 1.1 publié le 29/01/2024) sont vérifiées. **Reste (Martin)** : relire les deux textes ; reprendre le titre exact du document de Gadal sur l'original.

## ▶ REPRENDRE ICI (19/12/2026) – ANALYSE DE LA P1 FINIE (reste : rédaction, rangement)
**À dire à Claude** : « Fais `git pull`, lis `SUIVI.md` (REPRENDRE ICI) et `BRIEF_AGENTS.md`. »

**Fait le 18-19/12** (scripts dans `01_remote_sensing/scripts/`, résultats dans `01_remote_sensing/resultats/`) :
1. Option (a) et inventaire provisoire (13 sites) ; lecture du vérificateur des 491 candidats Z (4 vérificateurs) et des 17 B non relus.
2. Lecture de Lou (planche 4, 157 vignettes ; codes recopiés depuis son Excel, gardé dans `resultats/4_LOU_A_REMPLIR_zone_6x6_original.xlsx`) → `accord_lecture_4.py`.
3. **Inventaire final `data/sites_inventaire.gpkg`** : **35 sites confirmés** (couche `sites`), 29 possibles (couche `possibles`) ; fusion à 50 m + 4 doublons vus à l'œil (`inventaire_final.py`, `OEIL`). 35 ≥ 30 : E et H faits une seule fois (règle de Lou).
4. C et D sur les 35 sites, lecture à l'œil par 8 lecteurs à l'aveugle (`controle_oeil_sites.py`) ; valeurs retenues = l'œil (diamètre, anneaux, usage).
5. E – typologie sur la forme seule (`typologie.py`), comparaison avec la forme + le relief ; H – `PARAMETRES.md` + `resultats/sensibilite.csv` ; F – `BINOME.md` (chaque colonne décrite).
6. Vérificateur : `a_corriger` (18/12, nuit) → corrections faites (doublons, transcription, contrat C à deux dates, usage indéterminé, hypothèses de Gadal, typologie sans relief, figure, sensibilité Mahitsy NW, conclusions fragiles, README).
7. **Décisions de Lou du 19/12 appliquées** : 4 usages « indéterminé » ; D21 replacé sur l'anneau au NNE (centre lu sur Esri 1 m), relu à l'aveugle parmi 7 leurres (`planche_d21.py`) : « 1 » → **confirmé (35 sites)** ; colonne `forme_anneaux` (simple / emboîté / accolé, lecteurs 5 et 8 à l'aveugle, accord 35/35) : accolés B017, B028, Z134 ; Z134 sort du groupe B ; E et H refaits ; notebook `07_criteres_typologie.ipynb` ; `REFERENCES.md` (APA 7).

**Reste à faire** : (1) rangement fait le 19/12 (voir plus bas) ; (2) vérifier les références « à vérifier » de `REFERENCES.md` ; (3) rédaction de la P1.

**Décisions de Lou** : prises le 19/12 (voir point 7).

**Vérificateur (19/12)** : `valide` au 3e contrôle (centre de D21 gardé à l'œil, mesures automatiques d'un autre anneau vidées, accolé lu par 2 lecteurs, chiffres corrigés). **À regarder par Lou** : B031 (emboîté selon les lecteurs 1 et 2, simple selon le lecteur 8) ; B017 et B028 (accolés, avec « doute » du lecteur 8).

**Rangement (étape 8) : fait le 19/12, après l'accord de Lou sur les 5 points** (`git mv` : l'historique est gardé) :
1. Anciennes versions (`_v1`, `_v2`, `provisoire`) → `01_remote_sensing/figures/annexes/`, `resultats/annexes/`, `data/annexes/` (31 fichiers). **Écart à la liste acceptée** : `profils_vh_mensuels_v3.png` n'a pas été déplacé, car c'est la seule version de cette figure et le notebook 03 l'écrit à cet endroit (à déplacer quand même si Lou le souhaite) ; `candidats_v1v2_systeme.csv` reste aussi (« v1v2 » = détection v1 + v2, version actuelle).
2. Planches de lecture déjà lues (55 planches, dont les 7 de Lou de `A_FAIRE_LOU/`) → `figures/annexes/planches_lecture/`.
3. Les 2 modèles Excel vides de la racine supprimés ; `lecture_lou_complement_mahitsy_nw.xlsx` → `01_remote_sensing/resultats/`.
4. `A_FAIRE_LOU/` supprimé : la lecture de Lou (`4_LOU_A_REMPLIR_zone_6x6.csv`) est dans `01_remote_sensing/resultats/` ; `planche_4_lou.py` écrit désormais son modèle vide dans `data/lourd/` (il ne peut plus écraser la lecture de Lou).
5. `02_signature_malaza` → `02b_signature_malaza` ; `PLAN_AMELIORATIONS.md` → `docs/` ; code commun des notebooks 01, 02, 02b dans `01_remote_sensing/outils_p1.py` (81 lignes, avec un auto-test) ; images retirées des sorties (elles sont dans `figures/`).

| Notebook | Cellules | Lignes de code | Taille |
| --- | --- | --- | --- |
| 01_composites_sentinel2 | 64 → 64 | 501 → 479 | 5,17 → 0,13 Mo |
| 02_echantillons_dynamic_world | 19 → 19 | 193 → 154 | 4,0 → 0,02 Mo |
| 02b_signature_malaza | 18 → 18 | 342 → 303 | 2,72 → 0,05 Mo |

Vérificateur : `valide` (2e contrôle). Contrôles : notebooks 01, 02, 02b, 04 et 07 réexécutés du début à la fin (exports désactivés) : **mêmes chiffres** (seules différences : avertissements, exports non relancés, 200 versions Wayback au lieu de 199) ; données d'entraînement, de validation et inventaire identiques ; 3 figures à vignettes Esri/Wayback légèrement différentes au pixel (tuiles servies à nouveau par Esri). Notebooks 03, 05 et 06 non réexécutés (longs, Earth Engine, et 06 refait les planches de lecture) : leurs chemins modifiés ont été contrôlés un par un. Liens des `.md` et des notebooks : tous trouvés (restent seulement des morceaux de noms construits dans le code). README réécrits (`README.md` : arborescence réelle ; `01_remote_sensing/README.md` : les 8 notebooks, entrées, sorties, figures retenues, crédits, limites).
**Pas fait** : lignes de crédit dans les figures elles-mêmes (listées dans `01_remote_sensing/README.md`, à mettre dans les légendes du rendu) ; réduction des notebooks 03, 05 et 06 (relus par d'autres scripts cellule par cellule : les modifier casserait `sensibilite_rizieres.py` et les planches).

### Chiffres à citer dans le rendu
| Étape | Mesure | Valeur [IC 95 %] | n | Fichier |
| --- | --- | --- | --- | --- |
| B | Rappel v1+v2, test Mahitsy NW | 0,875 [0,53 ; 0,98] (7/8) ; hasard 0,357, P = 0,004 | 8 | `precision_accord_mahitsy_nw.csv` |
| B | Rappel v1 seul, Mahitsy NW | 0,25 [0,07 ; 0,59] | 8 | `precision_accord_mahitsy_nw.csv` |
| B | Précision v1+v2 (candidats confirmés), Mahitsy NW | 0,229 [0,133 ; 0,365] | 48 | `precision_accord_mahitsy_nw.csv` |
| B | Kappa lecteurs Mahitsy NW, 4 codes / sans « ? » | 0,22 [−0,03 ; 0,43] / 0,81 [0,46 ; 1,0] | 63 / 41 | `accord_lecteurs_mahitsy_nw.csv` |
| B | Kappa lecteurs option (a), 4 codes / sans « ? » | 0,30 [0,14 ; 0,46] / 0,65 [0,38 ; 0,92] | 44 / 28 | `accord_option_a.csv` |
| B | Kappa Lou / vérificateur planche 4, 4 codes / sans « ? » | 0,39 [0,30 ; 0,48] / 0,71 [0,59 ; 0,82] | 157 / 104 | `accord_lecture_4.csv` |
| B | Sites ratés dans les « 0 » du vérificateur | 0/40 = 0 [0 ; 0,09] → 0 [0 ; 34] sur 391 | 40 | `sites_rates_zeros_verificateur.csv` |
| B | Rappel de la détection v1+v2 sur les sites confirmés (50 m) | 0,66 [0,49 ; 0,79] (23/35) | 35 | `sensibilite.csv` |
| B | Inventaire final | 35 confirmés (dont Malaza), 29 possibles | – | `data/sites_inventaire.gpkg` |
| C | Diamètre à l'œil, 2025 contre 2017 (≤ 20 %), lecteurs 3 et 4 (+ 6 et 7 pour D21) | 0,88 [0,73 ; 0,95] (30/34) et 0,91 [0,77 ; 0,97] (31/34) | 34 | `controle_oeil_sites.csv` |
| C | Diamètre à l'œil, lecteurs 1-2 contre 3-4 (≤ 20 %) | 0,94 [0,81 ; 0,98] | 34 | `controle_oeil_sites.csv` |
| C | Diamètre automatique : deux dates / contre l'œil | 0,71 [0,55 ; 0,84] / 0,63 [0,46 ; 0,77] | 35 | `sensibilite.csv`, `controle_oeil_sites.csv` |
| C | Nombre d'anneaux, lecteur 1 contre 2 | 0,91 [0,78 ; 0,97] | 35 | `controle_oeil_sites.csv` |
| C | Forme des anneaux : emboîtés / accolés | 3/35 = 0,09 [0,03 ; 0,22] / 3/35 (B017, B028, Z134 ; lecteurs 5 et 8 d'accord 35/35 = 1,00 [0,90 ; 1,00]) | 35 | `sites_criteres.csv`, `forme_anneaux_lecteur5.csv`, `forme_anneaux_lecteur8.csv` |
| C | Sites en hauteur (sommet ou replat, TPI) | 31/35 = 0,89 [0,74 ; 0,95] (25 sommet, 6 replat, 4 versant) | 35 | `data/sites_inventaire.gpkg` |
| C | Médianes : diamètre / distance à la rizière / dénivelé | 62,5 m / 91 m / 2,3 m | 35 | `data/sites_inventaire.gpkg` |
| C | Malaza : diamètre (œil, bord extérieur) / automatique (axe) | 115 m / 104,7 m ; 2 anneaux (terrain) | 1 | `sites_criteres.csv` |
| D | Usage actuel, lecteur 1 contre 2 | 0,89 [0,74 ; 0,95] ; kappa 0,82 [0,63 ; 0,96] | 35 | `controle_oeil_sites.csv` |
| D | Usage automatique contre l'œil (v2) | 0,58 [0,41 ; 0,74] | 31 | `controle_oeil_sites.csv` |
| D | Usages retenus | herbe 16, cultivé 8, boisé 4, habité 3, indéterminé 4 | 35 | `data/sites_inventaire.gpkg` |
| E | Typologie (forme seule), k = 2 | silhouette 0,49 ; stabilité k-means médiane 1,00 (min 1,00), bootstrap médiane 1,00 (5e centile 0,54), sans une variable min 0,63 | 35 | `typologie_stabilite.csv` |
| E | Groupes | A : 32 simples ou accolés (≈ 59 m) ; B : 3 emboîtés, B018, B024, B031 (≈ 135 m, dénivelé 16 m) | 35 | `typologie_groupes.csv` |
| E | Comparaison forme + relief | silhouette 0,42 ; accord avec la retenue 1,00 | 35 | `typologie_stabilite_forme_relief.csv` |
| G | Surface de rizière corrigée (6 × 6 km) ; précision globale | 851 ha [732 ; 971] ; 0,975 [0,94 ; 1,00] | 100 | notebook 05, `verification_120_points_systeme.csv` |
| H | Sensibilité ±20 % : 23 cas + 5 variantes du groupe B, 4 conclusions fragiles (ci-dessous) | – | – | `sensibilite.csv`, `sensibilite_groupe_b.csv` |

**Conclusions fragiles à ±20 % (à écrire comme telles)** : rappel Mahitsy NW (0,62 si la tolérance baisse de 20 %) ; répétabilité automatique entre dates (0,83 si la tolérance monte à 24 %) ; nombre de sites « habités » de l'usage automatique (2 à 8) ; groupe B : inchangé (B018, B024, B031) avec le diamètre automatique ou ± 20 %, **mais 16 sites si l'on compte les anneaux au maximum des deux lecteurs** (le groupe B dépend de la règle « minimum ») ; emboîtement lecteurs 5 contre 8 : 30/35 = 0,86 [0,71 ; 0,94], kappa 0,21 (B031 lu simple par le lecteur 8) ; accolés B017 et B028 avec « doute » du lecteur 8 ; 13 sites sans largeur ni entrées (médiane pour la typologie ; sans ces variables, B identique).

### Étapes marquées `bloque` (meilleure valeur, cause)
- **B – détection automatique seule** : rappel 0,66 [0,49 ; 0,79] sur les 35 sites, précision 0,23 ; 3 approches (v1, v2, union) ; cause : fossés étroits sur image à 1 m, mêmes textures que pistes et diguettes. → la détection sert seulement à pré-trier, chaque site est confirmé à l'œil.
- **C – diamètre automatique** : meilleure valeur indépendante 0,71 [0,55 ; 0,84] (deux dates) ; 3 approches (deux dates, rayons/Hough, contre l'œil) ; cause : anneaux partiels, l'automatique prend l'anneau le plus marqué (D21 : 149 m contre 32 m à l'œil). → valeur retenue à l'œil (contrat atteint : 0,88-0,91).
- **D – usage automatique** : meilleure valeur 0,62 (v2, 13 sites) ; 0,58 [0,41 ; 0,74] sur 35 ; 3 approches (Dynamic World modal, probabilités + Open Buildings, sur 35 sites) ; cause : Dynamic World à 10 m pour des intérieurs de 20 à 200 pixels. → usage retenu à l'œil (contrat atteint : 0,89).
- **E** : pas bloquée (stabilité médiane 1,00), mais 2 groupes très inégaux (32 / 3) : présenter le groupe B comme une tendance.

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
4. **Rangement** (étape 8 de `docs/PLAN_AMELIORATIONS.md`) puis **rédaction de la P1**.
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
