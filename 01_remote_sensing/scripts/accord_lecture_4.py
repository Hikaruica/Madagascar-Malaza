"""Étape 3 : lecture de Lou (planche 4, 157 vignettes) contre celle du vérificateur.
1. accord (kappa avec et sans « ? », IC bootstrap ; accord brut, Wilson) ;
2. sites ratés dans les « 0 » du vérificateur : part des 40 « 0 » tirés au hasard que Lou lit « 1 » (Wilson) et nombre attendu sur ses 391 « 0 » ;
3. D repositionnés : point estimé = candidat + direction × distance (celle du vérificateur ; sinon la médiane de ses distances),
   puis recalé sur le maximum du score Hough v1 (cache du notebook 06) à moins de 40 m ; même anneau si moins de 50 m ;
4. règle de Lou : confirmé = « 1 » des deux lecteurs ; possible = « 1 » d'un seul ; sinon rejeté. Pour un anneau D : confirmé s'il est
   désigné par les deux lecteurs (D ou « 1 » d'un candidat à moins de 50 m), possible s'il ne l'est que par un seul.
Codes de Lou : recopiés (18/12) depuis son Excel (resultats/4_LOU_A_REMPLIR_zone_6x6_original.xlsx, colonnes B-D) vers A_FAIRE_LOU/4_LOU_A_REMPLIR_zone_6x6.csv (déplacé le 19/12 dans resultats/).
Seules transformations : « ? PAREIL QUE LA 80 » -> code ? + commentaire ; SO, O, NO -> SW, W, NW ; L087 « juste au dessus » -> N ;
L118 : texte écrit dans la colonne direction déplacé en commentaire.
Lancer depuis la racine du dépôt."""
import sys, glob, numpy as np, pandas as pd, geopandas as gpd, rasterio
sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from stats_accord import kappa_ic, wilson
R = '01_remote_sensing/resultats/'
lou = pd.read_csv('01_remote_sensing/resultats/4_LOU_A_REMPLIR_zone_6x6.csv', dtype=str).fillna('')
cle = pd.read_csv(R + 'cle_planche_4_lou.csv', dtype=str)
vz = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(glob.glob(R + 'lecture_verificateur_zone_6x6_part*.csv'))]).fillna('')
vr = pd.read_csv(R + 'lecture_verificateur_b_non_relus.csv', dtype=str).fillna('').merge(pd.read_csv(R + 'cle_planche_b_non_relus.csv', dtype=str), on='etiquette')
ver = pd.concat([vz[['id', 'code', 'direction', 'distance_m']], vr[['id', 'code', 'direction', 'distance_m']]])
t = (lou.rename(columns={'code': 'lou', 'direction': 'dir_lou', 'commentaire': 'com_lou'})[['etiquette', 'lou', 'dir_lou', 'com_lou']]
     .merge(cle, on='etiquette', validate='1:1').merge(ver.rename(columns={'code': 'ver', 'direction': 'dir_ver', 'distance_m': 'dist_ver'}), on='id', validate='1:1'))
t['lou'], t['ver'] = t.lou.str.strip().str.upper(), t.ver.str.strip().str.upper()
assert len(t) == 157
Z = gpd.read_file('data/candidats_v1v2_systeme.gpkg')[['id', 'geometry']]; B = gpd.read_file('data/sites_candidats.gpkg')[['id', 'geometry']]
pts = pd.concat([Z, B]).set_index('id').geometry
t['x'], t['y'] = t.id.map(pts.x), t.id.map(pts.y)

# 1. accord
print(pd.crosstab(t.lou, t.ver, margins=True, rownames=['Lou'], colnames=['vérificateur']))
acc = []
for nom, m in [('4 codes, 157 vignettes', t.lou.notna()), ('« ? » exclus', (t.lou != '?') & (t.ver != '?')),
               ('Z seuls (sans les 17 B), 4 codes', t.lot != 'b_non_relu')]:
    s = t[m]; k, lo, hi = kappa_ic(s.lou.values, s.ver.values); n = int((s.lou == s.ver).sum()); a, b = wilson(n, len(s))
    acc.append(dict(comparaison=nom, n=len(s), accord=n, accord_brut=round(n / len(s), 3), accord_ic95=f'[{a:.2f} ; {b:.2f}]', kappa=round(k, 3), kappa_ic95=f'[{lo:.2f} ; {hi:.2f}]'))
acc = pd.DataFrame(acc); print(acc.to_string(index=False)); acc.to_csv(R + 'accord_lecture_4.csv', index=False)

# 2. sites ratés dans les « 0 » du vérificateur
z0 = t[t.lot == 'zero_tire']; k = int((z0.lou == '1').sum()); a, b = wilson(k, len(z0)); n0 = int((vz.code.str.upper() == '0').sum())
rates = dict(n_zeros_tires=len(z0), lou_1=k, lou_D=int((z0.lou == 'D').sum()), lou_q=int((z0.lou == '?').sum()), taux_rates=round(k / len(z0), 3),
             ic95=f'[{a:.2f} ; {b:.2f}]', zeros_verificateur=n0, sites_rates_attendus=f'{k / len(z0) * n0:.0f} [{a * n0:.0f} ; {b * n0:.0f}]')
print('sites ratés dans les « 0 » :', rates); pd.DataFrame([rates]).to_csv(R + 'sites_rates_zeros_verificateur.csv', index=False)

# 3. D repositionnés
AZ = {'N': 0, 'NE': 45, 'E': 90, 'SE': 135, 'S': 180, 'SW': 225, 'W': 270, 'NW': 315}
dmed = float(pd.to_numeric(vz.distance_m, errors='coerce').median())   # distance médiane des D du vérificateur
S = np.load('data/lourd/cache_b/score_n.npy', mmap_mode='r')
with rasterio.open('data/lourd/esri_world_imagery_2025-05-24_1m.tif') as r: X0, Y1 = r.bounds.left, r.bounds.top
def recaler(x, y, rmax=40):
    l, c = int((Y1 - y) / 2), int((x - X0) / 2); k = rmax // 2
    w = np.asarray(S[max(l - k, 0):l + k + 1, max(c - k, 0):c + k + 1]); i, j = np.unravel_index(np.argmax(w), w.shape)
    return X0 + 2 * (max(c - k, 0) + j + 0.5), Y1 - 2 * (max(l - k, 0) + i + 0.5)
D = []
for _, r in t.iterrows():
    for qui, code, dirs in (('lou', r.lou, r.dir_lou), ('ver', r.ver, r.dir_ver)):
        if not dirs or dirs not in AZ: continue                       # D, ou « 1 » avec un 2e site indiqué (L002, L082)
        dist = float(r.dist_ver) if qui == 'ver' or (r.dir_ver == dirs and r.dist_ver) else dmed
        a = np.radians(AZ[dirs]); xe, ye = r.x + dist * np.sin(a), r.y + dist * np.cos(a)
        xr, yr = recaler(xe, ye)
        D.append(dict(etiquette=r.etiquette, id=r.id, lecteur=qui, code=code, direction=dirs, distance_m=round(dist), x_estime=round(xe), y_estime=round(ye),
                      x=round(xr), y=round(yr), recalage_m=round(float(np.hypot(xr - xe, yr - ye)))))
D = pd.DataFrame(D)
D = gpd.GeoDataFrame(D, geometry=gpd.points_from_xy(D.x, D.y), crs=32738)
# L018 : Lou écrit NE mais commente « au dessous à droite » (SE) : les deux directions sont gardées, marquées
amb = D[(D.etiquette == 'L018') & (D.lecteur == 'lou')]
if len(amb):
    r = t[t.etiquette == 'L018'].iloc[0]; a = np.radians(135); xe, ye = r.x + dmed * np.sin(a), r.y + dmed * np.cos(a); xr, yr = recaler(xe, ye)
    D = pd.concat([D, gpd.GeoDataFrame([dict(amb.iloc[0].drop('geometry')) | dict(direction='SE (commentaire)', x_estime=round(xe), y_estime=round(ye), x=round(xr), y=round(yr),
                   recalage_m=round(float(np.hypot(xr - xe, yr - ye))))], geometry=gpd.points_from_xy([xr], [yr]), crs=32738)], ignore_index=True)

# 4. statuts
n1 = (t.lou == '1').astype(int) + (t.ver == '1').astype(int)
t['statut'] = n1.map({2: 'confirme', 1: 'possible', 0: 'rejete'})
u = t[t.statut != 'rejete']; un = gpd.GeoDataFrame(u, geometry=gpd.points_from_xy(u.x, u.y), crs=32738)
anneaux = []          # même anneau : à moins de 50 m, ou même vignette et même direction (Lou n'a pas donné de distance)
D = D.sort_values('lecteur', ascending=False)                          # la position du vérificateur (avec distance) passe en premier
for i, g in D.iterrows():
    j = next((k for k, a in enumerate(anneaux) if a['geom'].distance(g.geometry) < 50 or (g.etiquette, g.direction) in a['visees']), None)
    if j is None: anneaux.append(dict(geom=g.geometry, lecteurs={g.lecteur}, etiquettes=[g.etiquette], visees={(g.etiquette, g.direction)}))
    else: anneaux[j]['lecteurs'].add(g.lecteur); anneaux[j]['etiquettes'].append(g.etiquette); anneaux[j]['visees'].add((g.etiquette, g.direction))
for a in anneaux:
    d = un.distance(a['geom']); proche = un[d < 50]
    a['candidat_proche'] = ' ; '.join(f'{r.id} ({r.statut})' for _, r in proche.iterrows())
    for _, r in proche.iterrows(): a['lecteurs'] |= {q for q, c in (('lou', r.lou), ('ver', r.ver)) if c == '1'}
    a['statut'] = 'deja_compte' if (proche.statut == 'confirme').any() else ('confirme' if a['lecteurs'] >= {'lou', 'ver'} else 'possible')
DA = gpd.GeoDataFrame(pd.DataFrame([dict(etiquettes=' ; '.join(a['etiquettes']), lecteurs='+'.join(sorted(a['lecteurs'])), candidat_proche=a['candidat_proche'],
                      statut=a['statut'], x=round(a['geom'].x), y=round(a['geom'].y)) for a in anneaux]), geometry=[a['geom'] for a in anneaux], crs=32738)
print(DA.drop(columns='geometry').to_string(index=False))
D.drop(columns='geometry').to_csv(R + 'd_lecture_4.csv', index=False); DA.to_file('data/d_repositionnes_zone_6x6.gpkg'); DA.drop(columns='geometry').to_csv(R + 'd_repositionnes_zone_6x6.csv', index=False)
t.to_csv(R + 'comparaison_lecture_4.csv', index=False)
print(t.groupby('lot').statut.value_counts().unstack(fill_value=0)); print('anneaux D :', DA.statut.value_counts().to_dict())
