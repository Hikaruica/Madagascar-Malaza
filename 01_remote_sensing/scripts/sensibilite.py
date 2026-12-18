"""Étape H, point 2 : sensibilité des réglages non calibrés, chacun à −20 % et +20 % (les autres inchangés).
Écrit resultats/sensibilite.csv (réglage, valeur, résultat, conclusion inchangée oui/non), en reprenant resultats/sensibilite_rizieres.csv.
Lancer depuis 01_remote_sensing/, après formes_sites.py, spectre_usages.py, inventaire_final.py et sensibilite_rizieres.py.
Réglages : seuils a contrario v1 et v2 (valeur du seuil ×0,8 / ×1,2, car ε × 1,2 tombe sur le même rang avec 3 tirages nuls),
distance de fusion (50 m), tolérance de répétabilité (20 %), seuil du TPI (±5 m), confiance des bâtiments Open Buildings (0,70)."""
import ast, json, os, subprocess, sys, numpy as np, pandas as pd, geopandas as gpd
nb = json.load(open('06_inventaire_sites.ipynb', encoding='utf-8'))['cells']
src = lambda i: ''.join(nb[i]['source'])
for i in (2, 4, 6): exec(src(i))
LOURD_08_10 = {'L2', 'th', 'THN', '(S_H, R_H)', 'NUL_H', 'SEUIL_H', 'hough_c'}   # calculs lourds des cellules 8 et 10 : remplacés par le cache
for i in (8, 10):                                   # fonctions et constantes seulement
    for n in ast.parse(src(i)).body:
        if isinstance(n, ast.FunctionDef) or (isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) not in LOURD_08_10): exec(ast.unparse(n))
L = lambda n: np.load(CACHE / f'{n}.npy')
S_H, R_H, S_O, R_O = L('score_n'), L('rayon_n'), L('score_o'), L('rayon_o')
NUL_H, NUL_O3 = [L(f'score_n_nul{g}') for g in range(3)], [L(f'score_o_nul{g}') for g in range(3)]
zone = gpd.read_file('../data/zone_systeme.geojson').to_crs(CRS)
sites = gpd.read_file('../data/sites_inventaire.gpkg', layer='sites')
out = []

def detection(f):
    v1 = candidats(S_H, R_H, f * seuil_a_contrario(NUL_H), 'v1'); v2 = candidats(S_O, R_O, f * seuil_a_contrario(NUL_O3), 'v2')
    z = pd.concat([v1, v2[[v1.distance(p).min() > 50 for p in v2.geometry]]], ignore_index=True)
    return z[(fusionner(z, 'v1') == z.index).values & z.within(zone.union_all()).values]
for f in (0.8, 1.0, 1.2):
    z = detection(f); rap = np.mean([z.distance(p).min() <= 50 for p in sites.geometry])
    if f == 1.0: assert len(z) == 491, len(z)        # contrôle : on retrouve les 491 candidats du notebook 06
    out.append(dict(reglage='seuils a contrario v1 et v2', valeur=f'× {f}', resultat=f'{len(z)} candidats ; rappel des {len(sites)} sites confirmés à 50 m : {rap:.2f}',
                    conclusion_inchangee=rap < 0.80, conclusion='la détection seule reste sous 80 % de rappel : elle sert seulement à pré-trier'))

ref = gpd.read_file('../data/sites_reference_gadal_accima.gpkg'); ref = ref[ref.meme_site_que.fillna('') == ''].reset_index(drop=True)
cf = gpd.read_file('../data/candidats_fenetre_mahitsy_nw.gpkg'); cf = cf[cf.fusionne_dans == cf.id]   # candidat gardé = fusionné dans lui-même
for f in (0.8, 1.0, 1.2):                           # tolérance de correspondance du test Mahitsy NW (erreur de position + rayon du site)
    k = sum(cf.distance(p).min() <= f * tol for p, tol in zip(ref.geometry, ref.tolerance_m))
    if f == 1.0: assert (k, len(ref)) == (7, 8), (k, len(ref))   # contrôle : rappel 7/8 du notebook 06
    out.append(dict(reglage='tolérance de correspondance (test Mahitsy NW)', valeur=f'× {f}', resultat=f'rappel v1+v2 {k}/{len(ref)} = {k / len(ref):.2f} ({len(cf)} candidats)',
                    conclusion_inchangee=k / len(ref) >= 0.80, conclusion='rappel de v1+v2 sur la référence ≥ 0,80'))

av = pd.read_csv('resultats/inventaire_avant_fusion.csv'); av = gpd.GeoDataFrame(av, geometry=gpd.points_from_xy(av.x, av.y), crs=32738)
def n_fusion(statut, d, autres=None):
    g, gardes = av[av.statut == statut], [] if autres is None else list(autres.geometry)
    k = 0
    for p in g.geometry:
        if all(p.distance(q) >= d for q in gardes): gardes.append(p); k += 1
    return k, gpd.GeoSeries(gardes[-k:] if k else [], crs=32738)
for d in (40, 50, 60):
    nc, gc = n_fusion('confirme', d); npos, _ = n_fusion('possible', d, autres=gpd.GeoDataFrame(geometry=gc))
    nc -= 1   # 61 m entre les deux : jamais fusionnés de 40 à 60 m ; doublon B017 / D18 vu à l'œil (inventaire_final.OEIL), retiré à chaque distance
    if d == 50: assert nc == len(sites), (nc, len(sites))
    out.append(dict(reglage='distance de fusion des doublons', valeur=f'{d} m', resultat=f'{nc} sites confirmés, {npos} possibles (avant les 2 doublons de possibles vus à l œil)',
                    conclusion_inchangee=nc >= 30, conclusion='au moins 30 sites confirmés : une seule typologie (règle de Lou)'))

fo = pd.read_csv('resultats/formes_sites.csv')
for t in (0.16, 0.20, 0.24):
    a = (fo.ecart_relatif_dates <= t).sum(); b = (fo.ecart_relatif_methodes <= t).sum()
    out.append(dict(reglage='tolérance de répétabilité du diamètre', valeur=f'{t:.0%}', resultat=f'deux dates {a}/{len(fo)} = {a / len(fo):.2f} ; deux méthodes {b}/{len(fo)} = {b / len(fo):.2f}',
                    conclusion_inchangee=(a / len(fo) < 0.80), conclusion='la répétabilité AUTOMATIQUE entre deux dates reste sous 80 % (« non » = conclusion fragile : passe au-dessus)'))
for s in (4, 5, 6):
    som = (fo.tpi_m > s).mean(); bas = (fo.tpi_m < -s).mean()
    out.append(dict(reglage='seuil du TPI (sommet / fond)', valeur=f'± {s} m', resultat=f'sommet {som:.2f} ; bas de pente ou fond {bas:.2f}',
                    conclusion_inchangee=som > 0.5, conclusion='la majorité des sites est en sommet'))

base = pd.read_csv('resultats/spectre_usages.csv').usage_actuel.value_counts()
for c in ('0.56', '0.70', '0.84'):
    f = f'resultats/spectre_usages.csv' if c == '0.70' else f'../data/lourd/spectre_usages_conf{c}.csv'
    if c != '0.70' and not os.path.exists(f):
        subprocess.run([sys.executable, '-W', 'ignore', '01_remote_sensing/scripts/spectre_usages.py', 'data/sites_inventaire.gpkg', 'sites',
                        '01_remote_sensing/resultats/formes_sites.csv', f[3:], '01_remote_sensing/resultats/sites_criteres.csv'], cwd='..',      # spectre_usages se lance depuis la racine
                       env=os.environ | {'CONF_BAT': c, 'PYTHONIOENCODING': 'utf-8'}, check=True, capture_output=True)
    u = pd.read_csv(f).usage_actuel.value_counts()
    out.append(dict(reglage='confiance minimale des bâtiments (Open Buildings)', valeur=c, resultat=' ; '.join(f'{k} {v}' for k, v in u.items()),
                    conclusion_inchangee=u.get('habité', 0) == base.get('habité', 0),
                    conclusion=f'nombre de sites « habités » de l usage automatique ({base.get("habité", 0)}) inchangé ; la classe la plus fréquente ({base.idxmax()}) reste la même'))

o = pd.DataFrame(out)
if os.path.exists('resultats/sensibilite_rizieres.csv'):
    r = pd.read_csv('resultats/sensibilite_rizieres.csv')
    o = pd.concat([o, pd.DataFrame(dict(reglage=r.reglage, valeur=r.valeur, resultat=[f'rizière {a} ha ; précision brute (100 points) {b}' for a, b in zip(r.surface_riziere_ha, r.precision_brute_100_points)],
                  conclusion_inchangee=r.conclusion_inchangee, conclusion='surface dans l\'IC validé [732 ; 971] ha et précision ≥ 0,80'))], ignore_index=True)
o['conclusion_inchangee'] = o.conclusion_inchangee.map({True: 'oui', False: 'non'})
o.to_csv('resultats/sensibilite.csv', index=False); print(o.to_string(index=False))
