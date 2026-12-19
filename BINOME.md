# Brief binôme – P2 et P3 (Martin)

> **Mode d'emploi :** copie tout ce fichier dans une nouvelle conversation Claude (claude.ai ou Claude Code ouvert dans le dossier du dépôt), puis écris : « Aide-moi à faire ma partie, en commençant par l'étape 1. »

---

## 0. IMPORTANT – Changement de cadre (17 décembre 2026)

Le professeur a précisé : ce serait **une erreur grave** de ne travailler que sur un site. Il faut étudier **un ensemble de sites à fossés formant une organisation territoriale** : contrôle des villages, des espaces rizicoles et des ressources en eau (sources, parfois lacs artificiels). Certains sites sont **emboîtés** (« poupées russes »), d'autres **uniques** et contrôlent **une à trois vallées rizicoles**. Il faut des **critères spectraux et morphologiques** pour les repérer, les classer et décrire leurs usages passés et actuels. Il ne répondra à aucune question : **nos choix doivent être argumentés**. Il encourage l'entraide entre groupes.

**Ce que ça change :**
- **Nouvelle question :** comment les sites à fossés autour de Malaza s'organisent-ils pour contrôler l'eau et les rizières ? Malaza devient le **site de référence** (c'est une double enceinte).
- **P1 (Lou)** : inventaire des sites sur une zone élargie, critères de chaque site, usages actuels, typologie, rizières et eau sur la zone élargie. Livraison prévue : `data/sites_inventaire.gpkg` (un point par site + ses caractères) et les rasters élargis dans `data/rasters_p1/`.
- **P2 (Martin)** : l'**organisation territoriale** : répartition des sites (plus proche voisin, Ripley, DBSCAN), territoire de chaque site (zones d'influence, temps de marche), **nombre de vallées rizicoles contrôlées par chaque site**, sources probables tirées du relief, visibilité, comparaison avec le hasard. Les étapes de la section 3 restent valables, mais pour **tous** les sites.
- **P3 (Martin)** : l'ontologie du **système** : sites, enceintes emboîtées (`emboîtéDans`), vallées, rizières, sources, villages ; relations `contrôle`, `domine`, `alimente`. Requêtes possibles : « quels sites contrôlent plus d'une vallée ? », « quels sites sont emboîtés ? », « quelles sources sont dans le territoire d'un site emboîté ? ».
- **En attendant l'inventaire**, Martin peut écrire le code de la P2 sur les sites déjà connus : Malaza et les candidats de `data/sites_possibles.geojson`.
- **Entraide :** échanger les inventaires de sites avec les autres groupes, avec le même format de colonnes que `sites_inventaire.gpkg`, en citant la source.

### 0 bis. Inventaire FINAL des sites – à utiliser (18/12/2026)

Fichier : **`data/sites_inventaire.gpkg`** (EPSG:32738, UTM 38S). Il remplace `data/annexes/sites_inventaire_provisoire.gpkg` (gardé pour l'historique, ne plus l'utiliser).
- **Couche `sites` : 35 sites confirmés** (dont **Malaza = B024**), sur la zone de 6 × 6 km (`data/zone_systeme.geojson`). Confirmé = vu comme site à fossé (`1`) par **deux lecteurs indépendants, à l'aveugle** (vérificateur + Lou). **C'est la seule couche pour tes statistiques.**
- **Couche `possibles` : 29 sites vus par un seul lecteur.** À montrer à part (autre symbole), **jamais dans les statistiques**. Elle n'a que les colonnes d'identification.
- Confiance de la lecture : kappa entre les deux lecteurs sans les « ? » = 0,71 [0,59 ; 0,82] (planche 4, n = 104) et 0,65 [0,38 ; 0,92] (option (a), n = 28). Sites ratés par le vérificateur dans ses « 0 » : 0/40 [0 ; 0,09].

**Colonnes de la couche `sites`** (une valeur manquante = non mesurable, jamais estimée) :

| Colonne | Unité / valeurs | Ce que c'est |
| --- | --- | --- |
| `id` | B…, Z…, D… | B = liste du balayage, Z = détection automatique sur 6 × 6 km, D = anneau désigné à côté d'un candidat |
| `nom` | texte | « Malaza » pour B024, vide sinon |
| `source` | `reference`, `B_option_a`, `B_planche_4`, `Z_planche_4`, `D_planche_4`, `D_relecture` | lot de lecture d'où vient le site (`D_relecture` = D21, replacé sur l'anneau décrit par Lou puis relu à l'aveugle parmi 7 leurres, 19/12) |
| `lecteurs` | `ver+lou` | les deux lecteurs ont dit « 1 » |
| `statut` | `confirme` | toujours confirmé dans cette couche |
| `confiance` | texte | accord mesuré des deux lecteurs sur le lot du site |
| `absorbe` | id séparés par « ; » | doublons fusionnés dans ce site (fusion à 50 m, plus 2 doublons vus à l'œil) |
| `position_centre` | `candidat` ou `oeil` | `oeil` = centre placé à la main sur l'image à 1 m (D21) ; sinon centre du candidat |
| `x`, `y` | m (UTM 38S) | point du site (candidat lu) |
| `lon`, `lat` | degrés (WGS84) | même point |
| `x_centre`, `y_centre` | m (UTM 38S) | centre de l'anneau mesuré automatiquement (à utiliser pour les distances) |
| `diametre_retenu_m` | m | diamètre extérieur (bord extérieur du fossé), **moyenne de deux lecteurs à l'œil** ; répétable entre la photo de 2014 (version Wayback 2017) et 2025 à l'œil (≤ 20 %) : 30/34 = 0,88 [0,73 ; 0,95] et 31/34 = 0,91 [0,77 ; 0,97] (deux autres lecteurs) |
| `methode_diametre` | texte | comment le diamètre a été obtenu |
| `diametre_auto_m` | m | diamètre automatique (36 rayons) : **ne pas utiliser seul** (accord avec l'œil 0,63) |
| `n_anneaux_retenu` | 1, 2, 3 | nombre de fossés **concentriques**, minimum des deux lecteurs ; Malaza = 2 (terrain, Gadal) ; 1 pour un site accolé |
| `forme_anneaux` | `simple`, `emboîté`, `accolé` | remplace `emboite` (Lou, 19/12). Emboîté = fossés l'un dans l'autre (B018, B024, B031) ; accolé = deux enceintes côte à côte (B017, B028, Z134 : vus par les lecteurs 5 et 8 à l'aveugle, accord 35/35 ; Z134 aussi par Lou) ; simple = 29 sites |
| `source_anneaux` | texte | origine du nombre d'anneaux |
| `largeur_fosse_m` | m | largeur du fossé (36 rayons, automatique) ; **vide pour les 13 sites où le diamètre automatique s'écarte de plus de 20 % de l'œil** (l'automatique a mesuré un autre anneau) |
| `n_entrees`, `entrees_azimuts` | nombre ; degrés depuis le nord | coupures de l'anneau principal (automatique, indicatif) ; **vide pour les 13 sites où le diamètre automatique s'écarte de plus de 20 % de l'œil** (l'automatique a mesuré un autre anneau) |
| `circularite` | 0 à 1 | 1 − écart-type du rayon / rayon (1 = cercle parfait) ; **vide pour les 13 sites où le diamètre automatique s'écarte de plus de 20 % de l'œil** (l'automatique a mesuré un autre anneau) |
| `surface_interieure_m2` | m² | surface du disque intérieur (diamètre automatique) ; **vide pour les 13 sites où le diamètre automatique s'écarte de plus de 20 % de l'œil** (l'automatique a mesuré un autre anneau) |
| `ecart_relatif_dates` | sans unité | écart de diamètre automatique entre 2017 et 2025 (erreur de mesure, pas un changement) |
| `altitude_m`, `pente_deg` | m ; degrés | Copernicus GLO-30 (2024) |
| `tpi_m` | m | altitude − moyenne de l'anneau de 150 à 500 m (positif = en hauteur) |
| `position` | `sommet`, `replat`, `versant`, `bas de pente ou fond` | règle du TPI (± 5 m) |
| `dist_riziere_m` | m | distance à la rizière la plus proche (carte RF validée, étape G) |
| `denivele_riziere_m` | m | altitude du site − altitude de cette rizière |
| `d_ndvi_seche`, `d_ndvi_humide`, `d_ndmi_…`, `d_vh_…` | sans unité ; dB pour VH | intérieur − anneau témoin de même surface, saison sèche (juil.-sept.) et humide (janv.-mars), 2022-2025 |
| `signature_fosse_ndvi_seche` | sans unité | NDVI du fossé − NDVI intérieur en saison sèche |
| `part_arbres`, `part_cultures`, `part_herbe` | 0 à 1 | probabilités moyennes Dynamic World 2025 à l'intérieur |
| `part_riziere` | 0 à 1 | part de rizière RF à l'intérieur |
| `n_batiments_interieur` | nombre | bâtiments Google Open Buildings v3 (confiance ≥ 0,70) à l'intérieur |
| `usage_auto` | 4 classes | usage automatique : **ne pas utiliser seul** (accord avec l'œil 0,58) |
| `usage_retenu` | `habite`, `cultive`, `boise`, `herbe`, `indetermine` | **usage actuel à utiliser** : à l'œil, quand les 2 lecteurs sont d'accord (31/35 = 0,89 [0,74 ; 0,95]) ; `indetermine` sinon (4 sites) |
| `usage_source` | texte | origine de `usage_retenu` |
| `hypothese_usage_passe` | texte | **hypothèse**, jamais un fait : en hauteur (sommet, replat) = type 2 de Gadal possible (précisé emboîté ou simple) ; bas de pente = type 1 possible ; versant = indéterminé |
| `type_site` | `A` ou `B` | groupe de la typologie sur la **forme seule** (étape E ; lettres pour ne pas confondre avec les types 1 et 2 de Gadal) : **A** = 32 sites simples ou accolés, ≈ 59 m ; **B** = 3 sites emboîtés, grands (≈ 135 m), plus hauts au-dessus de la rizière (dénivelé médian 16 m contre 2 m) : B018, B024 (Malaza), B031 ; silhouette 0,49 |

**Limites à écrire dans P2/P3** : la liste peut manquer des sites que les deux lecteurs n'ont pas vus (jusqu'à 34 dans les « 0 » du vérificateur, borne haute de l'IC) ; 14 des 35 sites viennent d'un lot sans leurres (`source = B_planche_4`) : sans eux il n'en resterait que 20 ; le groupe B ne compte que 3 sites et change si l'on compte les anneaux au maximum des deux lecteurs au lieu du minimum (`sensibilite_groupe_b.csv`) ; l'emboîtement est peu répétable selon deux autres lecteurs (5 et 8 : kappa 0,21) et B031 est lu simple par le lecteur 8 ; le lecteur 8 a un doute sur les accolés B017 et B028 ; le nombre de sites « habités » dépend du seuil des bâtiments (de 2 à 8 sur ± 20 %, voir `01_remote_sensing/resultats/sensibilite.csv`).

**Où en est le projet et ce que tu dois faire maintenant : voir `SUIVI.md`** (mis à jour à chaque étape).

Le reste de ce fichier décrit le cadre initial (Malaza seul) : les méthodes restent valables, à appliquer à l'ensemble des sites.

## 1. Le projet en bref

- **Dossier en binôme**, Master 1 Géomatique (GMS), Aix-Marseille Université. **Rendu le 7 janvier 2027.**
- Le dossier a **3 parties, une par cours, notées séparément** : Remote sensing (P1), Geodata processing (P2), Geographic knowledge (P3).
- **Répartition :** Lou fait **P1**, Martin fait **P2 et P3**.
- **Approche choisie : géoarchéologie, avec un angle environnemental (l'eau).**
- **Site étudié : uniquement Malaza**, un site à fossés (ancien village fortifié en éperon barré) près de Mahitsy, à environ 30 km au nord-ouest d'Antananarivo. Centre de l'enceinte : 18,7681° S – 47,3523° E (repéré sur Sentinel-2, ±15 m ; à confirmer sur Pléiades). Occupé du XIIIe-XIVe au XIXe siècle, avec trois coffres funéraires.

**La question commune aux 3 parties :**
> *Comment les sites à fossés autour de Malaza s'organisent-ils pour contrôler l'eau et les rizières ?* (avant le 17/12 : « Malaza est-il placé pour contrôler l'eau et les rizières ? »)

Elle teste l'**hypothèse 1** du modèle de Sébastien Gadal (programme CNRS MADINTER) : les sources d'eau expliquent l'emplacement des sites « seigneuriaux » en hauteur. L'**hypothèse 3** (la disparition des forêts) sert de piste de discussion.

### Le modèle de Gadal (à connaître pour P2 et P3)
Gadal découpe l'espace autour d'un site en 4 unités :
- **S1** : le replat en hauteur, avec l'habitat, les tombes, les sources et une vue à 360° ;
- **S2** : la zone des populations « dominées » ;
- **S3** : les cultures sèches (manioc, riz pluvial) ;
- **S4** : les rizières irriguées en fond de vallée.

Il distingue deux types de sites : **type 1**, les sites familiaux de plaine, et **type 2**, les sites « seigneuriaux » en hauteur, qui contrôlent une à trois vallées rizicoles.

## 2. Comment les parties s'enchaînent

**P1 fournit les données → P2 les mesure → P3 les organise en connaissances.**

**Ce que Lou (P1) fournit – disponible depuis le 8 décembre 2026**, dans le dépôt, dossier **`data/rasters_p1/`** (tous en **UTM 38S, EPSG:32738**, emprise = la zone d'étude) :

| Fichier | Contenu | Pixel | Valeurs | No data |
| --- | --- | --- | --- | --- |
| `classification_rf_v3_2025.tif` | occupation du sol (Random Forest v3) | 10 m | 0 bâti / sol nu, 1 bois, 2 rizière, 3 tanety (collines : herbe et cultures sèches, unité S3) | 255 |
| `masque_eau_rizieres_2025.tif` | eau et rizières en eau (MNDWI saison humide 2025, seuil 0) | 10 m | 0 autre, 1 eau, 2 rizière | 255 |
| `MNT_altitude_GLO30_2024.tif` | altitude, MNT Copernicus GLO-30 (version 2024) | 30 m | mètres | −9999 |
| `pente_degres_GLO30_2024.tif` | pente calculée sur ce MNT | 30 m | degrés | −9999 |
| `riziere_rf_optique_2022_2025.tif` | **rizières : carte principale** (Random Forest Sentinel-2, 2022-2025) | 10 m | 0 autre, 1 rizière | 255 |
| `probabilite_riziere_rf_optique_2022_2025.tif` | probabilité de rizière de la carte principale | 10 m | 0 à 100 (%) | 255 |
| `riziere_xiao_2022_2025.tif` | rizières, carte de comparaison : règle de Xiao (au moins une image inondée de novembre à février) | 10 m | 0 autre, 1 rizière | 255 |
| `riziere_rf_s1s2_2022_2025.tif` et sa probabilité | annexe seulement (modèle radar + optique raté) : **ne pas utiliser** | 10 m | 0/1 et % | 255 |

Les codes des classes sont aussi dans `01_remote_sensing/resultats/codes_classification_v3.csv`. Les autres données utiles sont dans `data/` : la position de Malaza (`zone_malaza.geojson`, centre de l'enceinte repéré à ±15 m) et un second anneau possible, à vérifier (`sites_possibles.geojson`).

**À savoir avant de mesurer :**
- **Pour « les rizières », utiliser `riziere_rf_optique_2022_2025.tif`** (carte principale, mise à jour le 9 décembre 2026, notebook `01_remote_sensing/03_rizieres_radar_ml.ipynb`). Sur 100 points tirés au hasard et vérifiés à l'œil : précision globale 0,95 [0,91 ; 0,99], 87 % de ses pixels « rizière » sont de vraies rizières. **Surface de rizière corrigée de la zone : 175 ha [125 ; 237]** (la carte en compte 196 ha). Pour une surface, citer 175 ha avec son intervalle, pas la surface de la carte. Carte de comparaison : `riziere_xiao_2022_2025.tif` (218 ha). La v3 (127 ha) manque environ la moitié des rizières. Tout est fait sans altitude ni pente. **Limite : les rizières en terrasses sont mal vues** ; à dire si un résultat de P2 dépend des rizières de versant.
- **La carte des rizières est faite sans le relief.** La classification v3 n'utilise que les bandes et les indices Sentinel-2 des deux saisons, ni altitude ni pente. Mesurer « Malaza par rapport aux rizières et au relief » n'est donc pas circulaire. Seule nuance : les points d'entraînement des rizières ont été choisis sur des pentes < 3°.
- **La classification n'est pas parfaite :** précision globale 66 %, Kappa 0,53 (accord avec Dynamic World, pas une validation de terrain). Le bois et la rizière sont assez fiables ; le bâti / sol nu est souvent confondu avec la tanety. Détails : section 10 du notebook `01_remote_sensing/01_composites_sentinel2.ipynb`.
- **Le masque « eau / rizières » montre surtout la zone inondable :** il vient de la crue du 25 mars 2025 (section 8h). Pour « les rizières », préférer la classe 2 de la classification.
- **Pas d'eau permanente visible à 10 m** dans la zone : pour l'eau, utiliser les cours d'eau OpenStreetMap.
- Enceinte mesurée sur les photos haute résolution Esri Wayback (2010-2025) : **diamètre ≈ 106 m** à l'axe du fossé (105-108 m selon la date), fossé ≈ 6 m de large. Résultats : `01_remote_sensing/resultats/mesures_enceinte_malaza.csv`. Contour précis : seulement si les images Pléiades arrivent.

**En attendant ces données, Martin peut déjà :**
- commencer **P3**, qui ne dépend presque pas de P1 ;
- préparer le notebook **P2** avec ce qui ne dépend pas de P1 : cours d'eau OpenStreetMap, MNT, points aléatoires.

## 3. P2 – Geodata processing (Martin)

**Question :** Malaza est-il placé au hasard par rapport à l'eau, aux rizières et au relief ?
**Rendu :** un notebook Python commenté dans `02_geodata_processing/`, des graphiques et une carte.

1. **Préparer les couches** dans un notebook : la zone d'étude (`data/zone_malaza.geojson`), les cours d'eau OpenStreetMap (avec `osmnx` ou un export Overpass), le MNT, puis les données de P1 quand elles arrivent. Tout reprojeter en **UTM 38S (EPSG:32738)**.
2. **Mesurer pour Malaza :**
   - la distance au cours d'eau le plus proche et aux rizières ;
   - l'altitude, la pente et la position (sommet, versant ou fond de vallée) ;
   - la surface de rizières **visible depuis le site** (analyse de visibilité, ou *viewshed*, sur le MNT).
3. **Comparer avec le hasard :** tirer environ 500 points aléatoires dans la zone, mesurer les mêmes variables, puis situer Malaza dans la distribution (histogrammes, percentiles). *Exemple : « Malaza est plus haut que 95 % des points ».*
4. **Unités S1 à S4 :** découper la zone avec l'altitude, la pente et la classification de P1, puis calculer la surface de chaque unité.
5. **Option :** ajouter d'autres sites à fossés du secteur de Mahitsy, repérés par Gadal et Accima, pour ne pas tester un seul site.

**Calendrier conseillé :** préparation du 7 au 11 décembre, puis mesures et test du 12 au 16 décembre.

## 4. P3 – Geographic knowledge (Martin)

**Question :** comment décrire Malaza et son paysage de façon formelle, pour qu'une machine puisse l'interroger ?
**Rendu :** dans `03_geographic_knowledge/`, le schéma de l'ontologie, un fichier `.ttl` ou `.owl`, le graphe rempli, et 3 requêtes SPARQL avec leurs résultats.

1. **Classes :**
   - SiteÀFossés, avec deux sous-classes : SiteFamilial et SiteSeigneurial ;
   - les éléments du site et du paysage : Fossé, Enceinte, Tombe, Coffre, Source, CoursDEau, Rizière, CultureSèche, Bois, Replat ;
   - les unités S1, S2, S3, S4.
2. **Relations :**
   - spatiales : *estSituéSur*, *domine*, *estAdjacentÀ*, *estProcheDe* ;
   - fonctionnelles : *alimente* (source → rizière), *contrôle* (site → rizière) ;
   - partie-tout : *faitPartieDe*.
3. **Attributs :** période d'occupation, forme, diamètre, usage actuel (abandonné, cultivé, habité), et les résultats chiffrés de P2 (distance à l'eau, altitude…).
4. **Les 3 points de vue de Gadal :** sémantique (la définition), biophysique (la signature spectrale, vue en P1), morphologique (la forme et les limites).
5. **Remplir et interroger :** créer Malaza et ses éléments comme individus, avec Protégé ou Python `rdflib`. Ensuite, écrire 3 requêtes SPARQL, par exemple :
   - quels sites seigneuriaux dominent une vallée rizicole ?
   - quelles rizières sont alimentées par une source située en S1 ?
   - quels sites ont des tombes à sépultures secondaires ?

**Calendrier conseillé :** classes et relations du 7 au 11 décembre ; graphe rempli et requêtes du 12 au 18 décembre, une fois les chiffres de P2 connus.

## 5. Règles communes

- **Projection :** UTM 38S (EPSG:32738) ; données d'entrée en WGS84.
- **Saisons :** sèche = juillet-septembre ; humide = janvier-mars.
- **Python :** geopandas, rasterio, matplotlib (+ osmnx, rdflib pour P3).
- **Le mémoire de Sanley Accima** (Master 2) est un modèle de méthode : **le citer, ne rien recopier.**
- **Bibliographie en APA 7.**
- Chaque partie doit **se lire seule** : rappeler le sujet et Malaza en quelques lignes au début.
- **Pas de gros fichiers sur GitHub** (images, rasters) : seulement du code, de petits vecteurs et des figures PNG.

## 6. Travailler à deux sur GitHub

```
git clone https://github.com/Hikaruica/Madagascar-Malaza.git
```
- **Avant de travailler :** `git pull` pour récupérer le travail de l'autre.
- **Après chaque étape qui marche :** `git add .`, puis `git commit -m "message clair"`, puis `git push`.
- Chacun travaille dans **ses** dossiers (Lou : `01_remote_sensing/` ; Martin : `02_…` et `03_…`), ce qui évite les conflits.
- Le fichier `CLAUDE.md` du dépôt donne le contexte à Claude Code automatiquement.

## 7. Documents sources

Ils ne sont pas sur GitHub (droits d'auteur). Lou les partage à part :
- Gadal, S. – « Analyse spatiale » (modèle S1-S4, types 1-2, 4 hypothèses, ontologies géographiques) ;
- Accima, S. – mémoire de Master 2 (ACP, MNF, NDWI, Random Forest SPOT-6, Pléiades, distances aux cours d'eau) ;
- notes de terrain de juin 2025 (« MAHITSY NW 2025 », « MAFMAD 202507 ») et photos du secteur de Mahitsy ;
- « Peuplement de Madagascar » (contexte historique).

## 8. Consignes pour Claude (si ce fichier t'est donné)

- Explique simplement, en français, et commente chaque cellule de code.
- Avance **étape par étape** : propose un plan, attends la validation, puis code.
- Ne pas inventer de sources ni de données : si un chiffre manque, le dire.
- Pour P2, vérifie toujours les projections (EPSG:32738) avant de mesurer une distance.
- Pour P3, préfère un fichier Turtle lisible et des requêtes SPARQL testées avec `rdflib`.
