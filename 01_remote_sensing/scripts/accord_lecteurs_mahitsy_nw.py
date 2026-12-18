"""Accord Lou / vérificateur sur les 61 candidats hors référence de Mahitsy NW (kappa de Cohen + IC bootstrap)."""
import re, zipfile, numpy as np, pandas as pd
R = '01_remote_sensing/resultats/'

def lire_xlsx(f):  # openpyxl absent de l'environnement : lecture directe du XML
    z = zipfile.ZipFile(f)
    ss = [re.sub('<[^>]+>', '', s) for s in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode(), re.S)] if 'xl/sharedStrings.xml' in z.namelist() else []
    lignes = {}
    for r, t, v in re.findall(r'<c r="([A-Z]+\d+)"([^>]*?)(?:/>|>(.*?)</c>)', z.read('xl/worksheets/sheet1.xml').decode(), re.S):
        m = re.search(r'<v>(.*?)</v>', v) or re.search(r'<t[^>]*>(.*?)</t>', v)
        val = '' if not m else (ss[int(m.group(1))] if 't="s"' in t else m.group(1))
        col, ln = re.match(r'([A-Z]+)(\d+)', r).groups(); lignes.setdefault(int(ln), {})[col] = val
    rows = [lignes[k] for k in sorted(lignes)]
    return pd.DataFrame([[r.get(c, '') for c in rows[0]] for r in rows[1:]], columns=[rows[0][c] for c in rows[0]])

lou = lire_xlsx(R + 'lecture_lou_mahitsy_nw.xlsx')
ver = pd.read_csv(R + 'lecture_verificateur_mahitsy_nw.csv', dtype=str).fillna('')
norm = lambda s: s.str.strip().str.upper().str.replace('.0', '', regex=False)
t = lou[['id', 'code', 'direction', 'commentaire']].rename(columns=lambda c: c + '_lou' if c != 'id' else c).merge(
    ver[['id', 'code', 'direction', 'distance_m', 'commentaire']].rename(columns=lambda c: c + '_ver' if c != 'id' else c), on='id', how='outer', validate='1:1')
assert len(t) >= 61 and t.id.is_unique and t.code_lou.ne('').all() and t.code_ver.ne('').all(), 'ids ou codes manquants'
# candidats à lire en plus depuis le passage à 8 sites de référence (M013, M014) : ajoutés quand les deux lectures existent
fl, fv = R + 'lecture_lou_complement_mahitsy_nw.csv', R + 'lecture_verificateur_complement_mahitsy_nw.csv'
import os
if os.path.exists(fl) and os.path.exists(fv):
    cl, cv = pd.read_csv(fl, dtype=str).fillna(''), pd.read_csv(fv, dtype=str).fillna('')
    if cl.code.ne('').all():
        t = pd.concat([t, cl[['id', 'code', 'direction', 'commentaire']].add_suffix('_lou').rename(columns={'id_lou': 'id'}).merge(
            cv[['id', 'code', 'direction', 'distance_m', 'commentaire']].add_suffix('_ver').rename(columns={'id_ver': 'id'}), on='id', validate='1:1')], ignore_index=True)
t['code_lou'], t['code_ver'] = norm(t.code_lou), norm(t.code_ver)

def kappa(a, b):
    cats = sorted(set(a) | set(b)); po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan

def kappa_ic(a, b, n=10000, graine=0):
    rng = np.random.default_rng(graine); a, b = np.asarray(a), np.asarray(b)
    bs = [kappa(a[i], b[i]) for i in rng.integers(0, len(a), (n, len(a)))]
    return kappa(a, b), *np.nanpercentile(bs, [2.5, 97.5])

t = t.fillna('')
print(pd.crosstab(t.code_lou, t.code_ver, margins=True, rownames=['Lou'], colnames=['vérificateur']))
res = []
for nom, m in [(f'4 codes (1/D/0/?), {len(t)} candidats', slice(None)),
               ('« ? » exclus', (t.code_lou != '?') & (t.code_ver != '?'))]:
    s = t[m]; k, lo, hi = kappa_ic(s.code_lou.values, s.code_ver.values)
    res.append(dict(comparaison=nom, n=len(s), accord_brut=round((s.code_lou == s.code_ver).mean(), 3), kappa=round(k, 3), ic95_bas=round(lo, 3), ic95_haut=round(hi, 3)))
print(pd.DataFrame(res).to_string(index=False))
pd.DataFrame(res).to_csv(R + 'accord_lecteurs_mahitsy_nw.csv', index=False)
t.to_csv(R + 'comparaison_lectures_mahitsy_nw.csv', index=False)
print(t[(t.code_lou == 'D') | (t.code_ver == 'D')].to_string(index=False))

# --- D repositionnés : centres relus à l'œil sur le fond Esri 1 m avec une grille UTM de 20 m (± 10 m) ---
import geopandas as gpd
from shapely.geometry import Point
def wilson(k, n, z=1.96):
    c, h = (k + z * z / 2) / (n + z * z), z * np.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return c - h, c + h
assert np.allclose(wilson(7, 8), (0.529, 0.978), atol=1e-3)  # valeur du vérificateur : 7/8 -> [0,53 ; 0,98]
cand = gpd.read_file('data/candidats_fenetre_mahitsy_nw.gpkg')
ref = gpd.read_file('data/sites_reference_gadal_accima.gpkg').to_crs(32738)
D = pd.DataFrame([
    ('M023, M025', 'Lou + vérificateur', 749748, 7927998, 'anneau net ≈ 45 m'),
    ('M039', 'Lou + vérificateur', 751760, 7927500, 'anneau boisé ≈ 75 m'),
    ('M044', 'vérificateur seul', 751587, 7927603, 'haie en anneau ≈ 70 m'),
    ('M017', 'Lou seule', 749440, 7928075, 'forme ronde pâle, pas de fossé net : non confirmé')],
    columns=['candidats', 'lecteurs', 'x', 'y', 'vu'])
D = gpd.GeoDataFrame(D, geometry=gpd.points_from_xy(D.x, D.y), crs=32738)
for k, p in enumerate(D.geometry):
    dr, dc = ref.distance(p), cand.distance(p)
    D.loc[k, ['ref_proche', 'dist_ref_m', 'tol_ref_m', 'candidat_proche', 'dist_candidat_m']] = [ref.id[dr.idxmin()], round(dr.min()), ref.tolerance_m[dr.idxmin()], cand.id[dc.idxmin()], round(dc.min())]
D['site_reference'] = D.dist_ref_m <= D.tol_ref_m
print(D.drop(columns='geometry').to_string(index=False))
D.to_file('data/d_repositionnes_mahitsy_nw.gpkg')
D.drop(columns='geometry').to_csv(R + 'd_repositionnes_mahitsy_nw.csv', index=False)

# --- précision de la détection v1+v2 sur les réponses où les deux lecteurs sont d'accord ---
# vrai positif = site sous la croix ; D = faux positif (le site est à côté, retrouvé par un autre candidat) ; « ? » exclus
cand = cand[cand.fusionne_dans == cand.id]                       # fusion à 50 m (M003, M028, M055 absorbés)
hors = cand.id[~cand.dans_tolerance_reference.astype(bool)]
manque = sorted(set(hors) - set(t.id))
acc = t[t.id.isin(hors) & (t.code_lou == t.code_ver) & (t.code_lou != '?')]
n_ref = int(cand.dans_tolerance_reference.astype(bool).sum())   # candidats sur un des 8 sites de référence, non relus : comptés justes
print('hors référence pas encore lus par les deux :', manque or 'aucun')
prec = []
for nom, vp, n in [(f'{len(hors)} hors référence, accord seul', (acc.code_lou == '1').sum(), len(acc)),
                   (f'{len(cand)} candidats après fusion ({n_ref} sur la référence comptés justes)', (acc.code_lou == '1').sum() + n_ref, len(acc) + n_ref)]:
    lo, hi = wilson(vp, n); prec.append(dict(mesure=nom, vrais=int(vp), n=int(n), precision=round(vp / n, 3), ic95_bas=round(lo, 3), ic95_haut=round(hi, 3)))
print(pd.DataFrame(prec).to_string(index=False)); pd.DataFrame(prec).to_csv(R + 'precision_accord_mahitsy_nw.csv', index=False)
print('désaccords :', t.loc[t.code_lou != t.code_ver, ['id', 'code_lou', 'code_ver']].to_string(index=False))

# --- hasard : probabilité de retrouver au moins k des 8 sites avec le même nombre de points jetés au hasard (Poisson, comme le notebook 06) ---
fen = gpd.read_file('data/fenetre_test_mahitsy_nw.geojson').to_crs(32738).area.sum()
ref8 = ref[ref.meme_site_que.fillna('') == '']
p_i = 1 - np.exp(-len(cand) / fen * np.pi * ref8.tolerance_m.values ** 2)   # chance que chaque site ait un point au hasard dans sa tolérance
dist = np.array([1.0])
for q in p_i: dist = np.convolve(dist, [1 - q, q])                          # loi du nombre de sites retrouvés (Poisson-binomiale)
k_obs = 7
print(f'hasard : rappel attendu {p_i.mean():.3f} ; P(au moins {k_obs}/{len(p_i)} au hasard) = {dist[k_obs:].sum():.4f}')
