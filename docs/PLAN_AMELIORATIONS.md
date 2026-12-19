# Plan d'améliorations de la P1 – consignes pour Claude Code

> **Pour Claude Code :** lis d'abord `CLAUDE.md`, `README.md`, `BINOME.md` et `01_remote_sensing/README.md`.
> Travaille **une étape à la fois**, dans l'ordre. À la fin de chaque étape : commit + push, puis un **résumé simple en français** (ce qui a été fait, les chiffres clés, les limites) et **attends que Lou valide** avant de passer à la suite.
> Analyse critique complète : https://claude.ai/artifact/V1763XwkAG9vCrBCsZHT4b

## Règles communes

- Étude **uniquement sur Malaza** (centre 18,7681° S – 47,3523° E). Le site possible n° 2 est seulement signalé.
- Environnement conda `gms`, Earth Engine. Projection de travail EPSG:32738.
- **Jamais d'altitude ni de pente comme variables de classification** (sinon la P2 devient circulaire). Elles peuvent servir à choisir des échantillons ou des témoins.
- Ne rien inventer : si une donnée manque ou qu'un test échoue, le dire.
- Garder les versions précédentes (suffixes `_v3`, etc.) : on compare, on n'écrase pas.
- Chaque notebook se termine par une section « À noter pour la rédaction » avec les chiffres obtenus.
- Figures en PNG dans `01_remote_sensing/figures/`, tableaux en CSV dans `01_remote_sensing/resultats/`.
- Expliquer chaque cellule simplement (Lou débute).
- **Code court et simple : utilise le skill `ponytail`** pour chaque nouveau notebook (le plus petit code qui résout entièrement la tâche, pas de sur-ingénierie, réutiliser ce qui existe déjà). **Avant chaque commit, passe `ponytail-review`** sur le notebook modifié et corrige ce qu'il signale. On réduit le **code**, jamais les **explications** destinées à Lou.

## Règles de décision (pour décider seul, sans demander à Lou)

Ces règles viennent de l'analyse d'expert. Applique-les directement et **signale simplement dans ton résumé** la décision prise et pourquoi. Ne pose une question à Lou que si aucune règle ne couvre le cas.

1. **Validation indépendante, toujours.** Les points vérifiés à l'œil (les 105 de `verification_rizieres.csv`, les planches à 20 points) servent **uniquement** à la validation finale. Jamais à l'apprentissage, jamais pour régler un seuil ou un paramètre. Exclure aussi une zone de 50 m autour d'eux lors du tirage des points d'entraînement.
2. **Choisir un seuil ou un paramètre** (seuil de probabilité, nombre d'arbres, seuil d'indice) : par validation croisée sur des **blocs spatiaux** (500 m) des données d'entraînement, en maximisant le F1 de la classe étudiée. Puis l'appliquer **une seule fois** à la validation. Jamais un seuil « vu » sur les points de validation. **Attention :** cette validation croisée ne sert qu'à régler un seuil. Elle ne sert **pas à choisir entre des modèles** quand les étiquettes ont été fabriquées avec certaines variables : elle récompense alors le modèle qui recopie les étiquettes (c'est arrivé avec le radar, étape 1). Le choix du modèle se fait par principe (règle 4 bis), puis il est vérifié sur l'échantillon tiré au hasard.
3. **Préférer une règle publiée** à un seuil inventé : la règle d'inondation de Xiao (LSWI + 0,05 ≥ EVI ou NDVI au repiquage) et la chute de VH sur Sentinel-1 pour les rizières. Chercher dans la littérature la fenêtre de repiquage et les seuils pour les Hautes Terres de Madagascar ; citer la source dans le notebook ; si rien n'est trouvé, le dire et justifier le choix.
4. **Variables autorisées :** bandes, indices, variables temporelles et radar, et les variables issues d'une règle publiée (par exemple le nombre d'observations inondées de Xiao). **Interdites : altitude, pente et toute variable dérivée du relief** (la P2 deviendrait circulaire).
4 bis. **Pas de fuite d'étiquettes.** Une variable qui a servi à **définir** les étiquettes d'apprentissage (par exemple `n_inonde`, ou la chute de VH quand les rizières « sûres » sont définies par Xiao + VH) **ne doit pas être donnée au modèle**. Sinon le modèle recopie la règle et ses scores ne prouvent rien.
5. **Toujours donner l'incertitude :** intervalles de confiance à 95 % (Wilson) pour la précision, le rappel et le F1 ; préciser sur combien de points.
6. **Comparer à la version précédente** (v3 : 126 ha de rizière) dans un tableau, sans écraser les anciens fichiers.
7. **Vérification visuelle des planches : fais toi-même la première lecture.** Ouvre la planche PNG, regarde chaque vignette et propose un verdict (1 juste, 0 faux, « ? » incertain) avec une raison courte. Repères : *rizière* = mosaïque de parcelles plates et rectangulaires avec diguettes, en fond de vallée ou en terrasses ; *tanety* = colline en herbe ou buissons, champs rouges sur pente ; *bois* = taches vert foncé granuleuses avec ombres ; *bâti* = toits, cours, routes. Écris tes verdicts dans une colonne `verdict_claude`, puis montre à Lou **seulement les 0 et les « ? »** pour qu'elle confirme ou corrige dans la colonne `correct`. Les « ? » ne servent ni à l'apprentissage ni à la validation.
8. **Traçabilité :** tout résultat point par point est enregistré en CSV, et en GeoPackage s'il est spatial (à ouvrir dans QGIS). Rien ne doit exister seulement dans un notebook.
9. **Commit et push à la fin de chaque étape** (après `ponytail-review` si le skill est installé), avec un message clair.

---

## Étape 0 – Préparation (15 min)

1. `git pull`. Vérifie que l'environnement `gms` a bien `earthengine-api`, `geemap`, `rasterio`, `geopandas`, `scipy`, `scikit-learn`.
2. Remplace `ee.Initialize(project='madagascar-516817')` dans tous les notebooks par une lecture de la variable d'environnement `EE_PROJECT` (valeur par défaut : `madagascar-516817`). Explique dans le README comment Martin met son propre projet.
3. Crée `environment.yml` (`conda env export --from-history`).

## Étape 1 – Un modèle d'apprentissage dédié aux rizières (priorité 1)

**But :** mieux détecter les rizières, y compris en terrasses, avec un modèle **rizière / non-rizière** qui combine radar et optique.
Nouveau notebook : `01_remote_sensing/03_rizieres_radar_ml.ipynb`.

1. **Sentinel-1** (`COPERNICUS/S1_GRD`, mode IW, VV et VH) sur la zone, **2022-2025** (3 saisons rizicoles complètes).
   - Garder une seule orbite relative, ou vérifier que les orbites montante et descendante donnent des séries cohérentes.
   - Filtre anti-chatoiement (médiane focale 3 × 3, ou Lee raffiné si simple à faire). Valeurs en dB.
   - Composites tous les 12 jours ou mensuels.
2. **Variables temporelles par pixel :**
   - radar : VH minimum entre octobre et janvier (inondation au repiquage), VH maximum entre février et avril, amplitude (max − min), mois du minimum, moyenne et écart-type de VH/VV ;
   - optique (Sentinel-2, mêmes années) : percentiles 10, 50 et 90 du NDVI sur l'année, amplitude du NDVI, MNDWI maximum de novembre à avril, différence NDVI saison humide − saison sèche.
3. **Échantillons :**
   - *rizière candidate* : chute nette de VH au repiquage puis remontée (signature « en V », voir Remote Sensing 15(11):2785, 2023) ;
   - *non-rizière candidate* : pixels sans cette signature, tirés dans les classes tanety, bois et bâti de la v3 ;
   - tirer 60 candidats de chaque côté, à au moins 100 m les uns des autres, et produire une **planche de vérification** sur fond Esri World Imagery (vignettes de 150 m, numérotées). **Lou les vérifie à l'œil** dans `resultats/verification_rizieres.csv` (colonne `correct`). Les parcelles de rizière sont faciles à reconnaître à haute résolution (petites parcelles plates, diguettes, terrasses).
   - Seuls les points validés par Lou servent à l'apprentissage. **Attends cette validation avant de continuer.**
4. **Séparer entraînement et validation par blocs spatiaux** (par exemple une grille de 500 m : des blocs entiers en entraînement, d'autres en validation), pour éviter qu'un point de validation soit le voisin d'un point d'entraînement.
5. **Modèle :** Random Forest binaire (200 arbres) dans Earth Engine, avec en sortie une **carte de probabilité** de rizière, puis une carte binaire (seuil choisi sur la validation, à justifier).
6. **Évaluation :** matrice de confusion, précision globale, F1 de la classe rizière, **intervalle de confiance à 95 %** (méthode de Wilson). Importance des variables : le radar aide-t-il vraiment ?
7. **Comparaison** dans une figure à 4 panneaux : masque MNDWI, rizière v3, nouveau modèle, fond haute résolution. Tableau des surfaces. Vérifie en particulier les **rizières en terrasses** (point n° 13 de la planche v3).
8. **Export** de la carte binaire et de la probabilité dans `data/rasters_p1/` (EPSG:32738, 10 m). Mise à jour de `BINOME.md` pour Martin.

## Étape 2 – Comparer l'enceinte à des témoins équivalents (priorité 1)

Dans `02_signature_malaza.ipynb` (aujourd'hui `02b_signature_malaza.ipynb`) (renommé à l'étape 7) :

1. Repère dans la zone les **replats sommitaux** comparables à Malaza : pente < 5°, position topographique haute (TPI élevé sur 300 m), altitude à ± 20 m de celle de Malaza, à plus de 200 m de l'enceinte, sans anneau visible.
2. Garde 5 à 10 témoins qui ne se chevauchent pas : des disques de 40 m de rayon (même surface que l'intérieur de l'enceinte).
3. Calcule leur NDVI mensuel 2017-2025, avec la même méthode que pour l'enceinte.
4. Teste la différence enceinte − témoins, mois par mois : **test de Wilcoxon apparié**, séparément pour la saison des pluies (décembre-mai) et la saison sèche (juin-novembre). Donne la médiane de l'écart et son intervalle de confiance.
5. Figure : la courbe de l'enceinte, la médiane des témoins et leur enveloppe (minimum-maximum).
6. Conclusion honnête : l'écart persiste-t-il face à des témoins comparables ?

## Étape 3 – Précision : intervalles de confiance et surfaces corrigées

Pour la v3 et le nouveau modèle rizières : intervalle de confiance de la précision globale (Wilson), puis **surfaces corrigées par la matrice d'erreur** selon Olofsson et al. (2014), avec leurs intervalles. Tableau dans `resultats/precision_intervalles.csv`.

## Étape 4 – Double enceinte et entrées

1. Avec la même méthode des rayons que pour le fossé intérieur, cherche l'**anneau extérieur** entre 55 et 90 m du centre, sur les 4 photos Wayback. Donne son diamètre.
2. Repère les **coupures** : les rayons consécutifs où ni le fossé intérieur ni l'anneau extérieur ne sont détectés. Donne leur azimut (0° = nord) : ce sont des entrées possibles.
3. Figure : les deux cercles et les entrées sur la photo de 2025.

## Étape 5 – Chiffrer l'évolution autour du site (hypothèse 4)

1. Recale les photos Wayback de 2015 et 2025 l'une sur l'autre (décalage d'environ 10 m).
2. Dans un rayon de 200 m autour du centre, repère les **champs labourés** (sol rouge) par un seuil de couleur simple (rapport rouge/vert), puis produis une vignette de contrôle pour Lou.
3. Donne la surface de champs en 2015 et en 2025, et la différence en hectares.
4. Repère aussi les **taches claires** à l'intérieur de l'enceinte sur la photo de 2014, et exporte-les en GeoJSON. Lou les comparera à l'emplacement des trois coffres funéraires notés sur le terrain.

## Étape 6 – Planet NICFI (seulement si Lou a obtenu l'accès)

1. Vérifie l'accès à `projects/planet-nicfi/assets/basemaps/africa`. Sans accès, saute l'étape et dis-le.
2. Profils NDVI et NDMI à 4,8 m au travers du fossé, dans 4 directions, en saison sèche et en saison humide.
3. Question : le fossé est-il plus vert ou plus humide que le replat en saison sèche (marque de végétation positive) ?

## Étape 7 – TerrSet (sur ce PC)

TerrSet est installé sur ce PC. Avant de te lancer :

1. Vérifie que TerrSet peut être piloté depuis Python : `pip install pywin32` dans `gms`, puis teste `win32com.client.Dispatch("IDRISI32.IdrisiAPIServer")`. Si ça ne marche pas, cherche dans le dossier d'installation de TerrSet et son aide la méthode officielle pour lancer des modules en ligne de commande (fichiers macro `.iml` ou API). **Ne modifie aucun fichier système de TerrSet.** Si tu ne trouves pas, prépare les fichiers d'entrée et la liste des clics pour Lou.
2. Crée un projet TerrSet dans `C:\Users\molll\Madagascar-Malaza\terrset\` (dossier **hors Git** : ajoute-le au `.gitignore`).
3. **Comparaison de classifieurs :** importe les bandes des deux saisons (GeoTIFF → `.rst`), rastérise `entrainement_p1` et `validation_p1`, puis lance **MAKESIG**, **MAXLIKE** et l'équivalent de Random Forest disponible dans TerrSet (Decision Forest), avec **ERRMAT** sur les mêmes points de validation. Compare-les à la v3 d'Earth Engine dans un tableau.
4. **Incertitude :** MAXLIKE en sortie souple ou BAYCLASS, puis **CLU**. Carte des pixels incertains.
5. **Earth Trends Modeler :** exporte la série NDVI mensuelle 2017-2025 (108 images, zone de 3 × 3 km) et prépare le fichier de série temporelle TerrSet. Si l'analyse harmonique et la tendance (Theil-Sen, Mann-Kendall) ne peuvent pas être lancées depuis le code, écris pas à pas les clics que Lou fera dans l'interface.
6. Exporte les résultats en PNG et CSV dans `01_remote_sensing/figures/` et `resultats/` (avec le préfixe `terrset_`).

## Étape 8 – Remise en forme, tri du dépôt et allègement du code

**But :** un dépôt propre, lisible par un correcteur qui le découvre, avec des notebooks courts. Fais cette étape **en dernier**, quand les résultats sont stables. **Avant de supprimer ou déplacer quoi que ce soit, montre à Lou la liste complète et attends son accord.** N'efface jamais l'historique Git.

### 8a. Réduire le code des notebooks (skills `ponytail` puis `ponytail-review`)
1. Repère le code **répété** d'un notebook à l'autre : connexion à Earth Engine, masque des nuages, composites, indices, téléchargement des vignettes, styles des figures. Regroupe-le dans **un seul petit module** `01_remote_sensing/outils_p1.py` (quelques fonctions courtes et commentées en français), importé par les notebooks.
2. Dans chaque notebook : supprime le code mort, les cellules de test, les essais abandonnés, le code commenté et les `print` de débogage. Une cellule = une idée.
3. **Garde toutes les explications en markdown** destinées à Lou, et la section « À noter pour la rédaction ». C'est le code qu'on raccourcit, pas le texte.
4. Retire les images intégrées dans les sorties (elles sont dans `figures/`) et garde les sorties texte utiles (nombre d'images, surfaces, précisions).
5. **Vérifie que chaque notebook tourne du début à la fin** après la réduction (`jupyter nbconvert --execute`, avec `LANCER_EXPORT = False`) et que les chiffres clés n'ont pas changé. Mets un tableau avant/après dans ton résumé : nombre de cellules, de lignes de code et taille du fichier.
6. Passe `ponytail-review` sur chaque notebook et sur `outils_p1.py`, puis corrige.

### 8b. Ordre et noms des notebooks
Renomme dans l'ordre de lecture : `01_composites_masques`, `02_echantillons_dynamic_world`, `03_classification` (section 10 sortie du notebook 01), `04_rizieres_radar_ml`, `05_signature_malaza`, `06_terrset` (si l'étape 7 a été faite). Mets à jour tous les liens (README, BINOME, CLAUDE.md).

### 8c. Trier les figures et les résultats
- `figures/` et `resultats/` : seulement ce qui sert à la rédaction (la liste des figures retenues dans `01_remote_sensing/README.md`, mise à jour avec les nouveaux résultats).
- `figures/annexes/` et `resultats/annexes/` : les versions précédentes (`_v1`, `_v2`), la chronologie de l'eau image par image, les profils MNDWI, les essais de seuils.
- **À supprimer** (après accord de Lou) : les fichiers en double, les figures dont la conclusion est « rien de visible » et qui sont déjà résumées en une phrase, les fichiers temporaires.
- Noms de fichiers cohérents, en minuscules, sans accents ni espaces.

### 8d. Documentation
1. `README.md` (racine) : sujet, question, approche, les 3 parties avec un lien chacune, et l'arborescence réelle du dépôt.
2. `01_remote_sensing/README.md` : réécrit proprement. Pour chaque notebook : ce qu'il fait (2 lignes), ses entrées, ses sorties. Puis les figures retenues, numérotées comme dans la rédaction, et les limites.
3. `BINOME.md` : à jour pour Martin (rasters disponibles, nouveaux résultats, limites).
4. `CLAUDE.md` : la zone n'est plus « provisoire » ; ajoute `ponytail` et `ponytail-review` dans le tableau des outils ; liste des notebooks à jour.
5. `REFERENCES.md` (APA 7) à partir de la section « Références » de l'analyse critique. Marque « à vérifier » tout ce qui n'a pas été contrôlé.
6. Une ligne de crédit sous chaque figure qui utilise des données tierces (Esri Wayback, Copernicus Sentinel, Dynamic World, Planet NICFI).
7. Supprime ce fichier `PLAN_AMELIORATIONS.md` à la toute fin, ou déplace-le dans `docs/` : il n'a pas sa place dans le rendu.

### 8e. Vérification finale
- `git status` propre, aucun fichier lourd ajouté par erreur.
- Tous les liens des README fonctionnent.
- Un résumé final pour Lou : ce qui a été supprimé, déplacé et réduit, et ce qu'il reste à faire.
