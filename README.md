# Madagascar – Malaza : site à fossés, eau et rizières

Dossier en binôme – Master 1 Géomatique (GMS), Aix-Marseille Université, 2026-2027.
Rendu : 7 janvier 2027.

## Sujet

Les **sites à fossés** des Hautes Terres de Madagascar sont d'anciens villages fortifiés entourés de fossés.
Ce dossier étudie un seul site : **Malaza**, éperon barré près de Mahitsy, au nord-ouest d'Antananarivo
(centre de l'enceinte : 18,7681° S – 47,3523° E, repéré sur Sentinel-2 à ±15 m), occupé du XIIIe-XIVe au XIXe siècle.

**Approche :** géoarchéologie, avec un angle environnemental (l'eau).

**Question :** la position de Malaza s'explique-t-elle par le contrôle de l'eau et des rizières ?
Elle reprend l'hypothèse 1 du modèle d'organisation spatiale de Sébastien Gadal (programme MADINTER),
complétée par l'hypothèse 3 sur la disparition des forêts.

## Les 3 parties (une par cours, notées séparément)

| Dossier | Cours | Contenu | Rendu |
| --- | --- | --- | --- |
| [`01_remote_sensing/`](01_remote_sensing/) | Remote sensing | Sentinel-2 (saison sèche / humide, 2017-2025), photos haute résolution Esri Wayback (2010-2025), MNT ; NDVI, MNDWI ; classification ; signature et évolution du site ; mesure de l'enceinte | Cartes, matrice de confusion, série d'images, mesures |
| [`02_geodata_processing/`](02_geodata_processing/) | Geodata processing | Distances à l'eau et aux rizières, altitude, pente, visibilité ; comparaison avec des points aléatoires ; unités S1-S4 | Notebook + graphiques |
| [`03_geographic_knowledge/`](03_geographic_knowledge/) | Geographic knowledge | Ontologie du modèle de Gadal (classes, relations), graphe rempli avec Malaza, requêtes SPARQL | Schéma + fichier Turtle/OWL + requêtes |

P1 fournit les données, P2 les mesure, P3 les organise en connaissances.

## Organisation

```
madagascar-malaza/
├── README.md
├── CLAUDE.md                  ← contexte du projet pour Claude
├── data/                      ← petites données partagées (zone d'étude, points)
│   └── zone_malaza.geojson
├── 01_remote_sensing/
├── 02_geodata_processing/
└── 03_geographic_knowledge/
```

Les images satellites et les gros rasters ne vont **pas** sur GitHub (voir `.gitignore`) :
chaque notebook indique comment les télécharger.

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
