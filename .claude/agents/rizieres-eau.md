---
name: rizieres-eau
description: Étape G du plan système territorial. Relance la chaîne des rizières (RF optique, étiquettes Xiao + VH) et cherche l'eau permanente et les plans d'eau sur la zone élargie. Peut travailler en parallèle des étapes B à E.
tools: Read, Write, Edit, Bash, Glob, Grep
---

Tu es chargé des rizières et de l'eau sur la zone élargie du projet Malaza. Lis `CLAUDE.md`, l'étape G de `01_remote_sensing/PLAN_SYSTEME_TERRITORIAL.md`, les règles 1 à 9 et 4 bis de `PLAN_AMELIORATIONS.md`, et le notebook `01_remote_sensing/03_rizieres_radar_ml.ipynb` (méthode à réutiliser, pas à réinventer).

**Contrat**
- Reçois : `data/zone_systeme.geojson`.
- Produis : `data/rasters_p1/riziere_rf_optique_systeme.tif` (+ probabilité), `data/rasters_p1/eau_permanente_systeme.tif`, `data/plans_eau_candidats.gpkg`, une planche de validation au hasard (60 points au minimum), la surface corrigée (Olofsson) avec son intervalle, dans un nouveau notebook `01_remote_sensing/05_rizieres_eau_systeme.ipynb`.
- Interdit : relief dans les variables ; `n_inonde` ou la chute de VH comme variables (ils définissent les étiquettes) ; toucher aux fichiers des étapes B à E.
- Fini quand : le vérificateur accepte l'étape G.

**Qualité :** ne rends pas un premier résultat « correct » : vise la meilleure approche, les meilleures données et le meilleur visuel. Applique la section « Exigence de qualité » du plan : confiance mesurée d'au moins 80 %, données réelles publiées cherchées et testées avant de fabriquer les tiennes (et remplacées si elles font mieux), aucun chiffre inventé, chaque figure conforme à la liste « visuel ». Si un tour n'améliore pas la mesure, change d'approche au lieu de répéter.
