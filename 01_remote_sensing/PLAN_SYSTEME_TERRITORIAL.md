# Plan P1 – Le système territorial des sites à fossés (à partir du 17/12/2026)

> **Pour Claude Code :** lis d'abord `CLAUDE.md`, `README.md`, `BINOME.md` (section 0) et `etat_projet.json`.
> Ce plan **remplace les étapes 2 à 7** de `docs/PLAN_AMELIORATIONS.md`. Les **règles de décision** de ce fichier-là (1 à 9, et 4 bis) restent valables ici.
> Une étape à la fois. À la fin de chaque étape : contrôles du contrat → commit + push → mise à jour de `etat_projet.json` → résumé simple pour Lou. N'attends Lou que pour les vignettes 0 / « ? » (règle 7) ou si aucune règle ne couvre le cas.

## Pourquoi ce changement

Le professeur : étudier un seul site serait une erreur grave. Il faut un **ensemble de sites à fossés** formant une organisation territoriale (contrôle des villages, des rizières, des sources, parfois de lacs artificiels), avec des **critères spectraux et morphologiques** pour les repérer, les classer et décrire leurs usages passés et actuels. Certains sites sont **emboîtés** (poupées russes), d'autres **uniques** et contrôlent une à trois vallées rizicoles. **Chaque choix doit être argumenté** dans le notebook (zone, seuils, critères), car il ne répondra à aucune question.

## Comment le travail est organisé (contrats, contrôles, état)

Chaque étape a un **contrat** : ce qu'elle reçoit, ce qu'elle produit, les **contrôles** qui disent qu'elle est finie, et ce qui est interdit. **Une étape n'est finie que si tous ses contrôles passent** ; ce n'est pas l'impression d'avoir fini qui compte.

- **Contrôles automatiques** : écris-les comme une dernière cellule `verifier_etape_X()` dans le notebook, qui affiche OK ou la liste précise des défauts. Si un contrôle échoue : corrige **ce défaut précis**, relance, au plus 3 essais ; ensuite, arrête-toi et explique ce qui bloque.
- **Contrôles communs à toutes les étapes** : fichiers produits présents ; rasters et vecteurs en EPSG:32738 ; aucune variable de relief dans une classification ; aucun point vérifié à l'œil dans l'apprentissage (règle 1) ; intervalles de confiance donnés (règle 5) ; chaque choix justifié dans le texte.
- **État** : `etat_projet.json` (racine) liste les productions, leur version et ce dont elles dépendent. Quand une production change (par exemple la carte des rizières), marque `"a_revalider"` tout ce qui en dépend (côté P2 : prévenir Martin dans `BINOME.md`). On ne refait que ce qui est touché.
- **Dépendances** : A → B → (C, D en parallèle) → E → F. G (rizières et eau) ne dépend que de A et peut se faire en parallèle de B à E.

## Le graphe de travail (sous-agents)

Trois sous-agents sont définis dans `.claude/agents/`. Le **chef d'orchestre**, c'est toi (la session principale) : tu lances les nœuds dans l'ordre, tu passes les productions de l'un à l'autre, et tu ne déclares une étape finie que si le **vérificateur** l'accepte.

```
A (toi) ──► B detecteur-sites ──► verificateur ──► Lou (0 et « ? ») ──► C, D (toi, en parallèle) ──► E (toi) ──► verificateur ──► F (toi)
   └──────► G rizieres-eau (en parallèle de B à E) ──► verificateur ──────────────────────────────┘
```

- **Le producteur ne se note jamais lui-même** : chaque étape passe par `verificateur`.
- **Boucle de correction** : si le vérificateur rend `a_corriger`, renvoie **ses défauts précis** (pas « fais mieux ») au nœud concerné, et recommence jusqu'à ce que la confiance de l'étape atteigne 80 % (voir « Exigence de qualité »). Chaque tour doit essayer quelque chose de **réellement différent** ; si un tour n'améliore pas la mesure, change d'approche. Arrête-toi seulement sur `accepte`, ou sur `bloque` après au moins 3 approches différentes, et explique alors à Lou.
- **Parallèle seulement quand c'est indépendant** : G ne touche aucun fichier de B à E ; C et D écrivent des colonnes différentes. Sinon, on fait l'un après l'autre.
- **Une étape changée invalide la suite** : mets à jour `etat_projet.json` (statut `a_revalider`) et ne refais que ce qui en dépend.

## Exigence de qualité : recommencer jusqu'à au moins 80 % de confiance

**Personne ne s'arrête sur un résultat « correct » s'il peut être meilleur.** Chaque étape est refaite, avec une meilleure approche, de meilleures données ou un meilleur visuel, jusqu'à ce que sa **confiance mesurée atteigne au moins 80 %**. Ce n'est pas une impression : c'est un chiffre, calculé et vérifiable.

| Étape | Mesure de confiance (≥ 80 %) |
| --- | --- |
| B inventaire | **précision** (part des candidats confirmés comme sites) et **rappel** (part des sites confirmés que la détection automatique a trouvés, mesurée grâce au balayage complet) ≥ 0,80 |
| C formes | mesures **répétables** : écart entre deux dates ou deux méthodes ≤ 20 % du diamètre, pour au moins 80 % des sites |
| D spectre et usages | usage actuel **confirmé à l'œil** sur la photo haute résolution pour au moins 80 % des sites |
| E typologie | groupes **stables** : même groupe pour au moins 80 % des sites quand on relance (autre graine, autre méthode : hiérarchique contre k-means) ; silhouette donnée |
| G rizières et eau | **borne basse** de l'intervalle à 95 % de la précision globale ≥ 0,80, sur un échantillon tiré au hasard |
| Figures | les 8 points de la liste « visuel » ci-dessous, tous cochés par le vérificateur, qui regarde l'image |

**Visuel (chaque figure du rendu) :** titre clair ; légende complète ; échelle ; flèche du nord sur les cartes ; unités sur les axes ; sources des données et date (« Copernicus Sentinel-2, 2025 », « Esri World Imagery Wayback », etc.) ; texte lisible une fois imprimé ; couleurs lisibles par un daltonien.

**Données réelles d'abord, jamais rien d'inventé :**
- Avant de fabriquer une donnée soi-même, **chercher s'il existe une donnée réelle publiée** qui fait mieux, et la tester : par exemple **JRC Global Surface Water** (eau permanente, plans d'eau, lacs artificiels possibles), **ESA WorldCover** et **Dynamic World** (occupation du sol), **OpenStreetMap** (cours d'eau, villages, routes), **Copernicus GLO-30** (relief), les inventaires de sites de Gadal, d'Accima et des autres groupes.
- **Si une donnée réelle fait mieux que la nôtre** (mesure de confiance plus haute sur le même échantillon de validation), **la remplacer**, garder l'ancienne version (suffixe `_vN`) et écrire pourquoi.
- **Tout chiffre doit pouvoir être retrouvé** : fichier, cellule ou source publiée. Une source citée doit avoir été ouverte et lue. Une valeur manquante reste manquante et est signalée, jamais estimée « au jugé ».

**Quand on ne peut pas atteindre 80 % :** on ne fait **jamais** semblant. Après au moins 3 approches réellement différentes (autre méthode, autre donnée, autre seuil justifié), ou si la même limite revient (par exemple la résolution des images), le vérificateur rend `bloque` avec : ce qui a été essayé, la meilleure confiance obtenue avec son intervalle, et la cause. Le résultat est alors présenté honnêtement comme une **limite**, avec ce qui permettrait de la lever (Pléiades, terrain…). Un plafond annoncé honnêtement vaut mieux qu'un 80 % inventé.

## Étape A – La zone élargie (30 min)

> **Décision de Lou (18/12) : on garde le carré de 6 × 6 km.** La fenêtre Mahitsy NW (sites de Gadal, 1 à 2 km au nord-est) reste une **zone test** qui sert seulement à valider la détection ; elle n'entre pas dans le système étudié.

- **Reçoit :** `data/zone_malaza.geojson`, la carte des rizières actuelle.
- **Produit :** `data/zone_systeme.geojson`.
- **Choix à argumenter :** un carré d'environ **6 × 6 km** centré sur Malaza (à ajuster), qui contient au moins les vallées rizicoles visibles depuis Malaza, la plaine au sud et les candidats connus de `data/sites_possibles.geojson`. Écris en 3 lignes pourquoi cette taille (territoire de quelques sites voisins, temps de calcul, durée du dossier).
- **Contrôles :** zone en EPSG:32738 ; contient Malaza et tous les candidats existants.

## Étape B – L'inventaire des sites à fossés (1 jour)

- **Reçoit :** zone A, `sites_possibles.geojson`, photos Esri World Imagery / Wayback, Sentinel-2.
- **Produit :** `data/sites_inventaire.gpkg` (un point au centre de chaque site), `resultats/inventaire_sites.csv`, planches de vérification.
- **Méthode :**
  1. **Candidats automatiques** (critère morphologique + spectral) : sur l'image haute résolution, chercher des **anneaux** (détection de contours puis transformée de Hough en cercles, rayons de 20 à 90 m) ; sur Sentinel-2, chercher des **anneaux de NDVI plus élevé en saison sèche** (le fossé reste plus vert, vu sur Malaza). Garder les candidats trouvés par l'un ou l'autre.
  2. **Balayage systématique** en complément : la zone découpée en vignettes de 300 m sur fond haute résolution, numérotées, pour ne rater aucun site que la détection automatique manque.
  3. **Lecture des planches** (règle 7) : ta première lecture (site / pas site / « ? »), Lou confirme les 0 et les « ? ».
  4. Pour chaque site confirmé : identifiant, coordonnées du centre, source (détection auto, balayage, autre groupe, Gadal / Accima).
- **Contrôles :** Malaza présent ; chaque site a un verdict confirmé ; aucun doublon à moins de 50 m ; taux de détection automatique donné (combien de sites confirmés la méthode automatique a-t-elle trouvés ?).
- **Entraide :** prévoir que des sites venant d'autres groupes puissent être ajoutés avec la colonne `source`.

## Étape C – Les critères morphologiques de chaque site (0,5 jour)

- **Reçoit :** inventaire B, photos haute résolution, MNT.
- **Produit :** colonnes ajoutées à `sites_inventaire.gpkg`.
- **Critères** (méthode des 36 rayons déjà utilisée pour Malaza) : diamètre de chaque anneau, **nombre d'anneaux (simple / emboîté)**, largeur du fossé, circularité, nombre et orientation des **entrées** (coupures), surface intérieure ; **position** : altitude, dénivelé par rapport au fond de vallée le plus proche, position topographique (sommet, replat, versant, plaine ; indice TPI). Le relief sert ici à **décrire** les sites, pas à classer des pixels : c'est permis.
- **Contrôles :** chaque site a un diamètre et un nombre d'anneaux ; incertitude de mesure donnée (écart entre dates ou entre rayons) ; Malaza retrouve ≈ 106 m et 2 anneaux.

## Étape D – Les critères spectraux et l'usage actuel (0,5 jour)

- **Reçoit :** inventaire B, Sentinel-2 2017-2025, Sentinel-1, classification v3, carte des rizières, Wayback.
- **Produit :** colonnes ajoutées à `sites_inventaire.gpkg` + figures.
- **Critères spectraux :** pour chaque site, NDVI intérieur − NDVI d'un anneau témoin de même surface, en saison des pluies et en saison sèche ; même chose pour le NDMI (humidité) et le VH radar ; signature du fossé (NDVI sur l'anneau du fossé − intérieur) en saison sèche.
- **Usage actuel :** part de chaque classe (bâti, bois, rizière, tanety) à l'intérieur de l'enceinte, puis catégorie **habité / cultivé / boisé / abandonné en herbe**, avec la règle de classement écrite ; évolution 2010 → 2025 sur Wayback (champs ou maisons qui apparaissent).
- **Usage passé :** seulement des **hypothèses argumentées** à partir de la forme et de la position (emboîté et en hauteur → site seigneurial ou royal possible ; simple et en plaine → site familial possible, types de Gadal). Les écrire comme hypothèses.
- **Contrôles :** chaque site a ses critères aux deux saisons ; règle de l'usage actuel écrite et appliquée ; aucune affirmation d'usage passé présentée comme un fait.

## Étape E – La typologie (0,5 jour)

- **Reçoit :** critères C et D.
- **Produit :** colonne `type` dans l'inventaire, `figures/typologie_sites.png`, `resultats/typologie.csv`.
- **Méthode :** variables standardisées, classification ascendante hiérarchique (adaptée à peu de sites) et k-means pour comparaison ; nombre de groupes choisi avec l'indice de silhouette ; description de chaque groupe en mots simples et comparaison avec les catégories du professeur et de Gadal (emboîtés / uniques ; type 1 / type 2).
- **Contrôles :** silhouette donnée ; chaque groupe décrit ; si les sites sont trop peu nombreux pour une typologie statistique (moins de 8), le dire et proposer une typologie par règles simples.

## Étape G – Rizières, eau et lacs sur la zone élargie (1 jour, en parallèle de B à E)

- **Reçoit :** zone A ; la méthode du notebook `03_rizieres_radar_ml` (RF optique, étiquettes Xiao + VH, règles 1 à 4 bis).
- **Produit :** `data/rasters_p1/riziere_rf_optique_systeme.tif` (+ probabilité), `eau_permanente_systeme.tif`, `data/plans_eau_candidats.gpkg`.
- **Méthode :** relancer la même chaîne sur la zone élargie ; validation au hasard (60 points au minimum) et surface corrigée (Olofsson) ; **eau permanente** : MNDWI élevé ET VH bas toute l'année ; repérer les **plans d'eau** et signaler ceux de forme régulière ou endiguée près d'un site (lacs artificiels possibles, à confirmer à l'œil).
- **Contrôles :** précision et surface corrigée avec intervalles ; comparaison avec la zone de 3 × 3 km sur la partie commune ; aucun relief dans les variables.

## Étape H – Robustesse (demandes de Gadal, 18/12) (0,5 jour, après E)

Gadal a partagé une grille de relecture d'un article (géosimulation markovienne) « à titre d'exemple » : on l'applique au P1.

- **Produit :** `PARAMETRES.md` et `01_remote_sensing/resultats/sensibilite.csv`.
- **1. Paramètres documentés** (`PARAMETRES.md`) : Random Forest (nombre d'arbres, mtry, graine), taille et provenance des échantillons d'apprentissage et de validation (nombre, source, saison), tous les seuils (Xiao +0,05, v1, v2, NDVI…), tolérances, dates et saisons des images (et nuages résiduels). Chaque valeur avec sa justification et l'endroit du code où elle est fixée.
- **2. Sensibilité** des réglages non calibrés : refaire les mesures avec chaque réglage à −20 % et +20 % (tolérance de détection, seuils v1/v2, règle de Xiao, seuil de probabilité des rizières). Tableau : réglage, valeur, résultat, conclusion inchangée oui/non.
- **3. Données non validées** (Wayback 2010-2025, NDVI 2017-2025, image Esri du 24/05/2025) : une validation, ou une phrase qui justifie son absence et ses conséquences.
- **4. Modèle de référence naïf** : garder et mettre en avant les comparaisons au hasard (détection) et aux cartes existantes (WorldCover, Dynamic World, OSM).
- **5. Erreurs contre changements réels** : toute évolution décrite (champs qui avancent, végétation) doit être comparée à l'erreur de la carte ou de la lecture.
- **6. Cohérence** : mêmes définitions (site, zone, classes) dans P1, P2 et P3 ; pas de redite entre une figure et un tableau.
- **7. Dépôt complet** : tout script et paramètre annoncé est dans GitHub ; le README dit comment recréer le cache `data/lourd/`.
- **Contrôles :** le vérificateur coche les 7 points ; une conclusion qui change à ±20 % est signalée dans le rendu comme fragile.

## Étape F – Livraison à Martin (30 min)

- `data/sites_inventaire.gpkg` complet, rasters de la zone élargie, mise à jour de `BINOME.md` (description de chaque colonne, unités, limites) et de `etat_projet.json`.
- **Contrôles :** Martin peut tout ouvrir sans autre fichier ; chaque colonne est décrite.

## Ensuite

Étape 8 de `docs/PLAN_AMELIORATIONS.md` (rangement, allègement avec `ponytail`, README, `REFERENCES.md`), puis la rédaction. **Abandonnés faute de temps :** TerrSet, Planet NICFI, comparaison de Malaza seul à d'autres sommets (remplacée par l'étape D sur tous les sites).
