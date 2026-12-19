# Madagascar – Le système territorial des sites à fossés autour de Malaza : eau et rizières

Dossier en binôme – Master 1 Géomatique (GMS), Aix-Marseille Université, 2026-2027.
Rendu : 7 janvier 2027.

## Sujet

Les **sites à fossés** des Hautes Terres de Madagascar sont d'anciens villages fortifiés entourés de fossés.
Ils ne fonctionnent pas isolément : ils forment une **organisation territoriale** qui contrôle les villages,
les espaces rizicoles et, pour certains, les ressources en eau (sources, parfois lacs artificiels).

Ce dossier étudie **l'ensemble des sites à fossés autour de Malaza** (secteur de Mahitsy, au nord-ouest d'Antananarivo).
**Malaza** (centre de l'enceinte : 18,7681° S – 47,3523° E, occupé du XIIIe-XIVe au XIXe siècle) sert de **site de référence** :
c'est une double enceinte (anneaux emboîtés), étudiée en détail.

**Approche :** géoarchéologie, avec un angle environnemental (l'eau).

**Question :** comment les sites à fossés autour de Malaza s'organisent-ils pour contrôler l'eau et les rizières ?
- quels **critères spectraux et morphologiques** (« hyper-paramètres ») permettent de les repérer, de les classer et de décrire leurs usages passés et actuels ?
- sites **emboîtés** (« poupées russes ») ou **uniques**, et **combien de vallées rizicoles** chacun contrôle-t-il (une à trois) ?

Elle reprend les hypothèses du modèle d'organisation spatiale de Sébastien Gadal (programme MADINTER) :
l'hypothèse 1 (les sources expliquent l'emplacement des sites), et en discussion les hypothèses 3 (forêts) et 4 (urbanisation).

**Changement de cadre (17 décembre 2026) :** le dossier portait d'abord sur Malaza seul. Il s'élargit au système de sites,
après l'indication du professeur qu'un site isolé ne permet pas d'étudier une organisation territoriale.
Le travail fait sur Malaza (rizières, signature, forme, évolution) reste la base de la partie 1.

## Les 3 parties (une par cours, notées séparément)

| Dossier | Cours | Contenu | Rendu |
| --- | --- | --- | --- |
| [`01_remote_sensing/`](01_remote_sensing/) | Remote sensing | Inventaire des sites à fossés ; critères spectraux et morphologiques ; usages actuels ; typologie ; carte des rizières et de l'eau ; Malaza en détail (signature, forme, évolution) | Inventaire, cartes, matrices de confusion, typologie |
| [`02_geodata_processing/`](02_geodata_processing/) | Geodata processing | Organisation territoriale : répartition des sites, territoire et vallées contrôlées par chaque site, sources probables, visibilité, comparaison avec le hasard | Notebook + graphiques + cartes |
| [`03_geographic_knowledge/`](03_geographic_knowledge/) | Geographic knowledge | Ontologie du système territorial (classes, relations : contrôle, domine, emboîté dans, alimente), graphe rempli avec tous les sites, requêtes SPARQL | Schéma + fichier Turtle/OWL + requêtes |

P1 fournit les données, P2 les mesure, P3 les organise en connaissances.

## Organisation

```
madagascar-malaza/
├── README.md, CLAUDE.md, BRIEF_AGENTS.md   ← présentation ; contexte et règles pour Claude
├── SUIVI.md, etat_projet.json             ← où en est le projet, chiffres à citer
├── BINOME.md                              ← ce que la P1 livre à Martin (colonnes décrites)
├── PARAMETRES.md, REFERENCES.md           ← réglages et sensibilité ; bibliographie (APA 7)
├── data/                                  ← zones, inventaire des sites (sites_inventaire.gpkg), points, rasters_p1/
│   └── annexes/                           ← anciennes versions
├── 01_remote_sensing/                     ← notebooks 01 à 07, outils_p1.py, scripts/, figures/, resultats/
├── 02_geodata_processing/
├── 03_geographic_knowledge/
└── docs/                                  ← ancien plan de travail (PLAN_AMELIORATIONS.md)
```

Les images satellites et les gros rasters ne vont **pas** sur GitHub (voir `.gitignore`) : chaque notebook indique comment les télécharger ; le cache `data/lourd/` se recrée (voir `PARAMETRES.md`).
Bibliographie : [`REFERENCES.md`](REFERENCES.md).

## Qui fait quoi

| Partie | Responsable |
| --- | --- |
| P1 Remote sensing | Lou |
| P2 Geodata processing | Martin |
| P3 Geographic knowledge | Martin |

Brief complet pour le binôme (et pour son Claude) : [`BINOME.md`](BINOME.md).

## Sources principales

- Gadal, S. – document de cours « Analyse spatiale » et programme MADINTER (CNRS).
- Accima, S. – mémoire de Master 2 (méthodes : ACP, MNF, NDWI, Random Forest sur SPOT-6, Pléiades). **Cité, pas recopié.**
- Notes et photos de terrain, juin 2025 (secteur de Mahitsy).
- Mille, A. (1970). *Contribution à l'étude des villages fortifiés de l'Imerina ancien (Madagascar)*.

## Paramètres et cache lourd
Tous les réglages de la P1, la sensibilité à ±20 % et **comment recréer le cache `data/lourd/`** (non suivi par Git) : voir [`PARAMETRES.md`](PARAMETRES.md).
