"""Étape 4 : inventaire final = sites confirmés de la liste B ∪ sites confirmés de la zone 6 × 6 km (Z et anneaux D), fusion à 50 m.
Règle de Lou (18/12) : confirmé = « 1 » des deux lecteurs ; possible = « 1 » d'un seul (couche `possibles`, hors statistiques).
Ordre de priorité de la fusion (le premier garde son identifiant) : B option (a) > B relus en planche 4 > Z > anneaux D.
Confiance mesurée : accord des deux lecteurs sur le lot d'où vient le site (kappa sans « ? », IC bootstrap 95 %).
Lancer depuis la racine du dépôt, après accord_lecture_4.py.
Réécrit data/sites_inventaire.gpkg avec les seules colonnes d'identification : relancer ensuite inventaire_colonnes.py (ou le notebook 07) pour remettre les colonnes C, D et E."""
import numpy as np, pandas as pd, geopandas as gpd
R = '01_remote_sensing/resultats/'
P = gpd.read_file('data/annexes/sites_inventaire_provisoire.gpkg', layer='sites'); A = gpd.read_file('data/annexes/sites_inventaire_provisoire.gpkg', layer='a_part')
c4 = pd.read_csv(R + 'comparaison_lecture_4.csv', dtype=str)
DA = gpd.read_file('data/d_repositionnes_zone_6x6.gpkg')
K = {'B_option_a': 'kappa sans « ? » 0,65 [0,38 ; 0,92], n = 28 (option (a))',
     'B_planche_4': 'lot sans leurres (17 « 1 » du vérificateur) : kappa non calculable ; 14/17 « 1 » de Lou',
     'Z_planche_4': 'kappa sans « ? » 0,71 [0,59 ; 0,82], n = 104 (planche 4)',
     'D_planche_4': 'anneau désigné par les deux lecteurs (planche 4) ; position estimée puis recalée sur le score Hough',
     'reference': 'site de référence (terrain, Gadal)'}

P['source'] = ['reference' if n == 'Malaza' else 'B_option_a' for n in P.nom]
P['lecteurs'] = 'ver+lou'
B4 = c4[c4.lot == 'b_non_relu']; Z4 = c4[c4.lot == 'positif_verificateur']
def pts(t, src):
    return gpd.GeoDataFrame(t.assign(source=src, nom='', lecteurs=[('ver' if v == '1' else '') + ('+lou' if l == '1' else '') for v, l in zip(t.ver, t.lou)]),
                            geometry=gpd.points_from_xy(t.x.astype(float), t.y.astype(float)), crs=32738)
# L154 : le contrôle sur l'image montre le même anneau que L110 (59 m entre les deux positions estimées, au-delà des 50 m) -> fusionné
m154 = DA.etiquettes.str.contains('L154'); m110 = DA.etiquettes.str.contains('L110') & (DA.statut == 'confirme')
assert m154.sum() == 1 and m110.sum() == 1
DA.loc[m110, 'etiquettes'] += ' ; ' + DA.loc[m154, 'etiquettes'].iloc[0]; DA = DA[~m154]
DA = DA.assign(id=[f'D{i + 1:02d}' for i in range(len(DA))], nom='', source='D_planche_4')
# D21 (L084, lecture de Lou) : position estimée mal placée. Lou (19/12) : anneau au nord-nord-est de la croix, à ≈ 50 m, distinct de B036.
# Centre lu sur l'image Esri 2025 à 1 m (grille de 10 m) : (748040 ; 7921905), à 44 m de la croix.
REPOS = {'D21': (748040.0, 7921905.0)}
# relecture à l'aveugle de D21 (19/12, scripts/planche_d21.py : D21 mêlé à 7 leurres, tous lus « 0 ») : le vérificateur lit « 1 » -> « 1 » des deux -> confirmé
v21 = pd.read_csv(R + 'lecture_verificateur_d21.csv', dtype=str).merge(pd.read_csv(R + 'cle_planche_d21.csv'), on='etiquette')
assert (v21[v21.id != 'D21'].code == '0').all()
if v21.code[v21.id == 'D21'].iloc[0] == '1':
    DA.loc[DA.id == 'D21', ['statut', 'lecteurs']] = ['confirme', 'lou+ver']
K['D_relecture'] = 'D21 : Lou (planche 4) + vérificateur (relecture à l aveugle avec 7 leurres, tous lus « 0 »)'
DA.loc[DA.id == 'D21', 'source'] = 'D_relecture'
for i, (x, y) in REPOS.items():
    m = DA.id == i; assert m.sum() == 1 and DA.etiquettes[m].iloc[0] == 'L084'
    DA.loc[m, 'geometry'] = gpd.points_from_xy([x], [y], crs=32738); DA.loc[m, ['x', 'y']] = [x, y]

def tous(statut):
    parts = [P.assign(statut='confirme')[['id', 'nom', 'source', 'lecteurs', 'statut', 'geometry']] if statut == 'confirme' else
             A[A.statut == 'possible'].assign(source='B_option_a', lecteurs='un seul')[['id', 'nom', 'source', 'lecteurs', 'statut', 'geometry']]]
    for t, src in ((B4, 'B_planche_4'), (Z4, 'Z_planche_4')): parts.append(pts(t[t.statut == statut], src)[['id', 'nom', 'source', 'lecteurs', 'statut', 'geometry']])
    parts.append(DA[DA.statut == statut][['id', 'nom', 'source', 'lecteurs', 'statut', 'geometry']])
    return gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=32738)

def fusionner(g, autres=None, d=50):
    """Fusion gloutonne dans l'ordre des lignes : un point à moins de d m d'un point gardé (ou d'un point de `autres`) est absorbé."""
    gardes, dans = [], []
    for _, r in g.iterrows():
        ref = [x for x in gardes] + ([] if autres is None else list(autres.itertuples()))
        p = next((x for x in ref if x.geometry.distance(r.geometry) < d), None)
        if p is None: gardes.append(r); dans.append('')
        else: dans.append(p.id)
    g = g.assign(fusionne_dans=dans)
    return g[g.fusionne_dans == ''].copy(), g[g.fusionne_dans != '']

avant = pd.concat([tous('confirme'), tous('possible')], ignore_index=True)     # gardé pour la sensibilité de la distance de fusion (étape H)
avant.assign(x=avant.geometry.x.round(1), y=avant.geometry.y.round(1)).drop(columns='geometry').to_csv(R + 'inventaire_avant_fusion.csv', index=False)
conf, abs_c = fusionner(tous('confirme'))
poss, abs_p = fusionner(tous('possible'), autres=conf)
# doublons vus à l'œil après la mesure des centres (étape C) : position D estimée trop loin de l'anneau réel pour la fusion à 50 m
OEIL = {'L006': ('B017', 'même anneau que B017 (centres mesurés à 61 m ; position D estimée)')}
for etq, (cible, raison) in OEIL.items():
    i = DA.id[DA.etiquettes.str.contains(etq)].iloc[0]; assert i in set(conf.id) and cible in set(conf.id)
    abs_c = pd.concat([abs_c, conf[conf.id == i].assign(fusionne_dans=cible)]); conf = conf[conf.id != i]
# possibles vus à l'œil dans un anneau déjà compté (contrôle du vérificateur, 18/12) ; D21 (L084, à 53 m de B036) est hors de l'anneau de B036 : gardé
OEIL_P = {'Z227': 'B026', 'Z231': 'B023'}       # Z227 dans l'enceinte de B026 (155 m) ; Z231 et B023 sur le même grand anneau
for i, cible in OEIL_P.items():
    assert i in set(poss.id) and cible in set(conf.id) | set(poss.id)
    abs_p = pd.concat([abs_p, poss[poss.id == i].assign(fusionne_dans=cible)]); poss = poss[poss.id != i]
for g in (conf, poss):
    g['absorbe'] = [' ; '.join(pd.concat([abs_c, abs_p]).query('fusionne_dans == @i').id) for i in g.id]
    g['confiance'] = g.source.map(K) if g is conf else '« 1 » d\'un seul lecteur : hors statistiques'
    w = g.to_crs(4326); g['x'], g['y'], g['lon'], g['lat'] = g.geometry.x.round(1), g.geometry.y.round(1), w.geometry.x.round(6), w.geometry.y.round(6)
for g in (conf, poss): g['position_centre'] = np.where(g.id.isin(list(REPOS)), 'oeil', 'candidat')   # oeil = centre placé sur l'image, gardé tel quel par formes_sites.py
cols = ['id', 'nom', 'source', 'lecteurs', 'statut', 'confiance', 'absorbe', 'position_centre', 'x', 'y', 'lon', 'lat', 'geometry']
f = 'data/sites_inventaire.gpkg'
conf[cols].to_file(f, layer='sites', driver='GPKG'); poss[cols].to_file(f, layer='possibles', driver='GPKG')
pd.concat([conf, poss])[cols].drop(columns='geometry').to_csv(R + 'inventaire_final_statuts.csv', index=False)
assert (conf.nom == 'Malaza').sum() == 1
print('confirmés :', len(conf), conf.source.value_counts().to_dict(), '| absorbés :', len(abs_c))
print('possibles :', len(poss), poss.source.value_counts().to_dict(), '| absorbés :', len(abs_p))
