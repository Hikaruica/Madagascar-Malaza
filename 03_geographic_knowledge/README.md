# P3 – Geographic knowledge : une ontologie des sites à fossés de Malaza

*Martin – Master 1 GMS, Aix-Marseille Université – décembre 2026. Ce document se lit seul ; il sert de base à la rédaction de la P3.*

## Sujet et question

Autour de Malaza (Mahitsy, à environ 30 km au nord-ouest d'Antananarivo), 35 anciens sites à fossés (villages fortifiés, XIIIe-XIXe siècle) ont été inventoriés en P1 sur une zone de 6 × 6 km. Malaza (B024), double enceinte de 115 m, est le site de référence. La P2 a mesuré leur organisation : vallées rizicoles, sources probables, territoires, vallées contrôlées, intervisibilité. La question commune est : *comment ces sites s'organisent-ils pour contrôler l'eau et les rizières ?* (hypothèse 1 du modèle de Gadal).

**Question de la P3 :** comment décrire ce système de façon formelle, pour qu'une machine puisse l'interroger et en tirer des conclusions ?

## Ce qui a été fait

| Fichier | Contenu |
| --- | --- |
| `ontologie_sites_fosses.ttl` | **Schéma**, écrit à la main et commenté : 37 classes, 20 relations, 22 attributs (Turtle, lisible dans Protégé) |
| `construire_graphe.py` | Remplit le graphe à partir de la P1 et de la P2 → `graphe_malaza.ttl` (4 427 triplets) |
| `01_ontologie_requetes.ipynb` | Chargement, **raisonnement OWL 2 RL**, 6 requêtes SPARQL, schéma, contrôle final |
| `figures/schema_ontologie.png` | Schéma de l'ontologie (tiré automatiquement du fichier Turtle) |
| `resultats/requete*.csv` | Résultats des requêtes |

## L'ontologie

**Classes.**
- **Sites** : `SiteAFosses`, avec trois sous-classes disjointes selon la forme des anneaux, `SiteSimple` (29), `SiteEmboite` (3) et `SiteAccole` (3). S'y ajoutent les deux types de Gadal, `SiteFamilial` (type 1) et `SiteSeigneurial` (type 2), qui sont des concepts : aucun site n'y est rangé à la main.
- **Éléments d'un site** : `Enceinte` (41), `Fosse`, `Entree`, `Tombe`, `CoffreFuneraire` (3, à Malaza).
- **Paysage** : `Vallee` (60), `ValleeRizicole` (38), `Talweg`, `Riziere` (52), `SourceProbable` (172), `Source`, `CoursDEau`.
- **Modèle de Gadal** : `Territoire` (35) et les unités `UniteS1` à `UniteS4` (une de chaque par territoire), disjointes entre elles.
- **Listes fermées** : `PositionTopographique` (sommet, replat, versant, bas de pente) et `UsageActuel` (habité, cultivé, boisé, herbe, indéterminé).

**Classes définies**, remplies par le raisonneur et non à la main :
- `SiteEnHauteur` = site de sommet ou de replat ;
- `SiteSeigneurialPossible` = `SiteEnHauteur` **et** qui contrôle au moins une `ValleeRizicole`. Ce sont les deux conditions observables du type 2 de Gadal. Le nom dit que c'est une hypothèse.

**Relations.**
- **Spatiales** : `aPourPosition` (est situé sur), `domine` (a vue sur une vallée), `voit` (intervisibilité, symétrique), `estProcheDe` (< 500 m, symétrique), `estAdjacenteA` (vallées, symétrique), `estDansTerritoireDe`, `estDansUnite`, `emboiteeDans` (transitive), `accoleeA` (symétrique).
- **Fonctionnelles** : `controle` (vue **et** ≤ 15 min de marche, sous-propriété de `domine`), `alimente` (source probable → rizière de sa vallée), `controleRiziere` (déduite par la chaîne `controle` ∘ `aPourRiziere`).
- **Partie-tout** : `faitPartieDe` (transitive) et son inverse `aPourPartie`, `aPourEnceinte`, `aPourTerritoire`.

**Les trois points de vue de Gadal.** Chaque attribut porte l'annotation `mlz:pointDeVue` :
- **sémantique** : usage, groupe, période, hypothèse d'usage passé ;
- **biophysique** : écarts de NDVI et de radar VH entre l'intérieur et l'extérieur, signature du fossé (P1) ;
- **morphologique** : diamètre, anneaux, circularité, altitude, TPI, distances, rizière vue et accessible (P1 et P2).

**Règles suivies.**
1. Réutiliser les standards : GeoSPARQL pour les géométries (WKT en EPSG:32738), SKOS et Dublin Core.
2. Séparer les faits des hypothèses (`…Possible`, `…Probable`, `hypotheseUsagePasse`, `fiabilite`).
3. Ne rien inventer : une valeur manquante ne crée pas de triplet, et seul le diamètre extérieur est connu.
4. Stocker les relations spatiales calculées en P2 avec leur définition exacte (`skos:definition`), car `rdflib` ne fait pas de calcul géométrique.

## Résultats

**Raisonnement (OWL 2 RL, `owlrl`)** : 4 817 triplets avant, environ 11 630 après (environ 6 800 déduits ; le compte exact varie de quelques unités d'une exécution à l'autre). Les 120 relations « contrôle » deviennent aussi « domine » (100 → 220). La chaîne de propriétés donne 120 relations « contrôle la rizière ». Le raisonneur classe 31 sites « en hauteur » et 31 « seigneuriaux possibles ». Le graphe est **cohérent** : `owlrl` signale les incohérences par des triplets « ErrorMessage » (et non par `owl:Nothing`) ; il n'en produit aucun, alors que le même contrôle détecte bien une erreur volontaire (un site à la fois simple et emboîté).

**Requêtes SPARQL** (les 3 premières répondent aux questions du sujet) :
1. **Quels sites contrôlent plus d'une vallée rizicole ?** 31 sites, de 2 à 8 vallées. Malaza en contrôle 3 (200 ha de rizière dans ces vallées).
2. **Quels sites sont emboîtés, et que dominent-ils ?** B018, B024 (Malaza) et B031 ont chacun 2 enceintes l'une dans l'autre, dominent 7 à 10 vallées rizicoles et en contrôlent 2 à 4. Tous trois sont « seigneuriaux possibles ».
3. **Quelles sources probables sont dans le territoire d'un site emboîté, et quelles rizières alimentent-elles ?** 21 sources (13 pour B018, 6 pour Malaza, 2 pour B031), toutes en S2, S3 ou S4 et **aucune en S1**. La plupart alimentent des rizières que le site contrôle.
4. *(complément)* Les sites seigneuriaux possibles par groupe de la P1 : 28 sur 32 en A, 3 sur 3 en B.
5. *(complément)* Les vallées contrôlées par plusieurs sites : 26, jusqu'à 19 sites pour la grande vallée centrale (180 ha).
6. *(complément)* La fiche de Malaza, rangée par point de vue de Gadal.

## Ce qu'on peut conclure

- L'ontologie rassemble dans une base unique et interrogeable les trois points de vue (définition, image, forme) et les résultats des P1 et P2. Elle permet de poser directement les questions du modèle de Gadal.
- **La définition opérationnelle du type 2 ne trie presque rien** : 31 sites sur 35 la remplissent, parce que presque toute hauteur domine une vallée (P2). Pour isoler un site seigneurial, il faut un critère qu'une colline quelconque ne remplit pas : l'emboîtement, la taille, le nombre de sites vus (Malaza : 21), ou des données de terrain (tombes, datations).
- « Des sources dans S1 » n'est pas testable avec un MNT de 30 m (requête 3).

## Limites

- Les relations spatiales dépendent des réglages de la P2 (15 min, 0,5 ha, œil à 1,6 m) : un autre réglage donnerait un autre graphe.
- Le profil OWL 2 RL ne sait pas compter : « au moins deux vallées » se fait par une requête SPARQL (`HAVING`), pas par une classe.
- Les informations de terrain (période, coffres funéraires) ne concernent que Malaza et sont rapportées sans vérification (`mlz:fiabilite`).

## Refaire les calculs

```
pip install rdflib owlrl          # + Graphviz (commande dot) pour le schéma
cd 03_geographic_knowledge
jupyter nbconvert --to notebook --execute --inplace 01_ontologie_requetes.ipynb
```
Le notebook relance `construire_graphe.py`, qui lit les résultats de la P2 : il faut donc avoir exécuté la P2 avant. Pour ouvrir l'ontologie dans Protégé : *File → Open* sur `ontologie_sites_fosses.ttl`, puis sur `graphe_malaza.ttl`.

Références : voir `../REFERENCES.md`, section « P3 ».
