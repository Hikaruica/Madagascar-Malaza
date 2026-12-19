"""Planche à l'aveugle des 17 candidats B « 1 » (agent) non tirés dans l'option (a) : étiquettes R01…, ordre au hasard.
Limite : la planche ne contient que des positifs de l'agent (pas de leurres) ; son accord ne se compare donc pas au kappa de l'option (a).
Deuxième lecture (Lou) : ces 17 vignettes sont ajoutées à la planche 4_LOU (étape 3). La clé cle_planche_b_non_relus.csv ne doit pas être ouverte par les lecteurs.
Réutilise les outils de planche du notebook 06 (cellules 2, 4, 6 et la fonction planches_candidats de la cellule 23). Lancer depuis 01_remote_sensing/."""
import json, pandas as pd
nb = json.load(open('06_inventaire_sites.ipynb', encoding='utf-8'))['cells']
src = lambda i: ''.join(nb[i]['source'])
for i in (2, 4, 6): exec(src(i))
c23 = src(23); exec(c23[c23.index('def planches_candidats'):c23.index("planches_candidats(hough_c")])
GRAINE_R = 20261219
st = pd.read_csv('resultats/annexes/inventaire_provisoire_statuts.csv')
B = gpd.read_file('../data/sites_candidats.gpkg')
r = B[B.id.isin(st.id[st.statut == 'non_relu'])].sample(frac=1, random_state=GRAINE_R).reset_index(drop=True)
assert len(r) == 17
r['etiquette'] = [f'R{i:02d}' for i in range(1, len(r) + 1)]
r[['etiquette', 'id']].to_csv('resultats/cle_planche_b_non_relus.csv', index=False)
planches_candidats(r, 'planche_b_non_relus', 'Étape B : relecture à l\'aveugle de 17 candidats', lambda c: c.etiquette,
                   'Étiquette seule, ordre tiré au hasard : ni l\'identifiant, ni la source, ni la lecture précédente.')
print(len(r), 'vignettes')
