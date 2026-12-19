"""Étape 3 : planche de Lou (à l'aveugle). Contient : tous les candidats Z codés 1, D ou ? par le vérificateur, 40 de ses « 0 » tirés au hasard
(graine écrite, pour mesurer les sites ratés dans ses « 0 »), et les 17 candidats B non relus (planche R : deuxième lecture).
Tout est mélangé, étiquettes neutres L001…, sans les réponses du vérificateur. Clé : resultats/cle_planche_4_lou.csv (à ne pas ouvrir par Lou).
Lancer depuis 01_remote_sensing/."""
import json, glob, pandas as pd
nb = json.load(open('06_inventaire_sites.ipynb', encoding='utf-8'))['cells']
src = lambda i: ''.join(nb[i]['source'])
for i in (2, 4, 6): exec(src(i))
c23 = src(23); exec(c23[c23.index('def planches_candidats'):c23.index("planches_candidats(hough_c")])
GRAINE_4 = 20261220
ver = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(glob.glob('resultats/lecture_verificateur_zone_6x6_part*.csv'))], ignore_index=True)
ver['code'] = ver.code.str.strip().str.upper()
Z = gpd.read_file('../data/candidats_v1v2_systeme.gpkg')
assert len(ver) == len(Z) == 491 and set(ver.id) == set(Z.id)
pos = ver[ver.code.isin(['1', 'D', '?'])].id
zeros = ver[ver.code == '0'].id.sample(40, random_state=GRAINE_4)
r = pd.read_csv('resultats/cle_planche_b_non_relus.csv')
B = gpd.read_file('../data/sites_candidats.gpkg')
sel = pd.concat([Z[Z.id.isin(pos) | Z.id.isin(zeros)][['id', 'geometry']].assign(lot=lambda d: d.id.map(lambda i: 'zero_tire' if i in set(zeros) else 'positif_verificateur')),
                 B[B.id.isin(r.id)][['id', 'geometry']].assign(lot='b_non_relu')], ignore_index=True)
sel = gpd.GeoDataFrame(sel, crs=Z.crs).sample(frac=1, random_state=GRAINE_4).reset_index(drop=True)
sel['etiquette'] = [f'L{i:03d}' for i in range(1, len(sel) + 1)]
sel[['etiquette', 'id', 'lot']].to_csv('resultats/cle_planche_4_lou.csv', index=False)
LOU = Path('figures/annexes/planches_lecture')   # planches déjà lues (rangement du 19/12)
for f in LOU.glob('4_LOU_A_LIRE_*.png'): f.unlink()
planches_candidats(sel, 'annexes/planches_lecture/4_LOU_A_LIRE', 'Étape B : lecture de Lou, à l\'aveugle', lambda c: c.etiquette,
                   'Étiquette seule, ordre tiré au hasard : ni l\'identifiant, ni la lecture du vérificateur.')
pd.DataFrame(dict(etiquette=sel.etiquette, planche=sel.index // 25 + 1, code='', direction='', commentaire='')).to_csv('../data/lourd/4_LOU_A_REMPLIR_zone_6x6_vide.csv', index=False)   # modèle vide hors dépôt : ne jamais écraser la lecture de Lou (resultats/)
print(sel.lot.value_counts().to_dict(), len(sel), 'vignettes,', (len(sel) - 1) // 25 + 1, 'planches')
