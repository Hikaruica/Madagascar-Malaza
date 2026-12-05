# P3 – Geographic knowledge : formaliser le modèle de Gadal

**Question :** comment décrire Malaza et son paysage de façon formelle, pour une machine ?

## Étapes
1. Classes : SiteÀFossés (SiteFamilial, SiteSeigneurial), Fossé, Enceinte, Tombe, Source, CoursDEau, Rizière, CultureSèche, Bois, Replat, unités S1-S4.
2. Relations : estSituéSur, domine, estAdjacentÀ, alimente, contrôle, faitPartieDe.
3. Attributs : période d'occupation, forme, diamètre, usage actuel, résultats chiffrés de P2.
4. Remplir le graphe avec Malaza (fichier Turtle), puis 3 requêtes SPARQL.

## Rendu
Schéma de l'ontologie, fichier `.ttl` ou `.owl`, graphe rempli, requêtes et résultats.
