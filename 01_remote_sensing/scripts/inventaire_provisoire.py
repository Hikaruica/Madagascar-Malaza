"""Étape B, fin de l'option (a) : règle de Lou (18/12), sans arbitrage.
confirmé = « 1 » des deux lecteurs (vérificateur + Lou) ; possible = « 1 » d'un seul (à part, hors statistiques) ; sinon rejeté.
Les « 1 » de l'agent non tirés dans l'option (a) n'ont pas encore deux lectures : couche à part `non_relu` (relus aux étapes 2-3)."""
import pandas as pd, geopandas as gpd
from shapely.geometry import Point
R = '01_remote_sensing/resultats/'
B = gpd.read_file('data/sites_candidats.gpkg')
t = pd.read_csv(R + 'comparaison_option_a.csv', dtype=str)
n1 = (t.lou == '1').astype(int) + (t.ver == '1').astype(int)
t['statut'] = n1.map({2: 'confirme', 1: 'possible', 0: 'rejete'})
B = B.merge(t[['id', 'lou', 'ver', 'statut']].rename(columns={'lou': 'lecture_lou', 'ver': 'lecture_verificateur'}), on='id', how='left')
B['statut'] = B.statut.fillna(B.lecture_agent.map({'1': 'non_relu'}))
assert B.statut.notna().all()
MALAZA = gpd.GeoSeries([Point(47.3523, -18.7681)], crs=4326).to_crs(32738)[0]
im = B.distance(MALAZA).idxmin(); assert B.distance(MALAZA)[im] < 50
B['nom'] = ''; B.loc[im, 'nom'] = 'Malaza'
if B.statut[im] != 'confirme': B.loc[im, 'statut'] = 'confirme'; B.loc[im, 'source'] += '+reference'   # site de référence connu (terrain)
B['confiance'] = B.statut.map({'confirme': '1 des deux lecteurs (vérificateur + Lou), lecture à l aveugle',
                               'possible': '1 d un seul lecteur', 'non_relu': '1 de l agent seul (à relire)', 'rejete': ''})
cols = ['id', 'nom', 'source', 'statut', 'lecture_agent', 'lecture_verificateur', 'lecture_lou', 'confiance', 'x', 'y', 'lon', 'lat', 'geometry']
sites, a_part = B[B.statut == 'confirme'][cols], B[B.statut.isin(['possible', 'non_relu'])][cols]
f = 'data/annexes/sites_inventaire_provisoire.gpkg'
sites.to_file(f, layer='sites', driver='GPKG'); a_part.to_file(f, layer='a_part', driver='GPKG')
B[cols].drop(columns='geometry').to_csv(R + 'annexes/inventaire_provisoire_statuts.csv', index=False)
print(B.statut.value_counts().to_dict()); print('confirmés :', list(sites.id))
