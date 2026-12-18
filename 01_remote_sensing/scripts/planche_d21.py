"""Deuxième lecture à l'aveugle de D21 (anneau de L084 repositionné le 19/12 selon Lou). Règle de Lou : « 1 » des deux lecteurs -> confirmé, sinon possible.
Pour ne pas montrer un positif seul, D21 est mélangé à 7 leurres : candidats lus « 0 » par Lou ET par le vérificateur (planche 4), tirés au hasard.
Étiquettes V01…V08 dans un ordre tiré au hasard ; clé resultats/cle_planche_d21.csv (à ne pas ouvrir par le lecteur).
Réutilise les outils de planche du notebook 06 (cellules 2, 4, 6 et planches_candidats de la cellule 23). Lancer depuis 01_remote_sensing/."""
import json, pandas as pd
nb = json.load(open('06_inventaire_sites.ipynb', encoding='utf-8'))['cells']
src = lambda i: ''.join(nb[i]['source'])
for i in (2, 4, 6): exec(src(i))
c23 = src(23); exec(c23[c23.index('def planches_candidats'):c23.index("planches_candidats(hough_c")])
GRAINE_V = 20261221
t = pd.read_csv('resultats/comparaison_lecture_4.csv', dtype={'lou': str, 'ver': str})
leurres = t[(t.lou == '0') & (t.ver == '0')].sample(7, random_state=GRAINE_V)[['id', 'x', 'y']]
d21 = pd.DataFrame([dict(id='D21', x=748040.0, y=7921905.0)])   # centre placé à l'œil (REPOS de inventaire_final.py) ; D21 est maintenant dans la couche sites
v = pd.concat([d21, leurres]).sample(frac=1, random_state=GRAINE_V).reset_index(drop=True)
v = gpd.GeoDataFrame(v, geometry=gpd.points_from_xy(v.x, v.y), crs=CRS); v['etiquette'] = [f'V{i:02d}' for i in range(1, len(v) + 1)]
v[['etiquette', 'id']].to_csv('resultats/cle_planche_d21.csv', index=False)
planches_candidats(v, 'planche_d21_aveugle', 'Relecture à l\'aveugle de 8 vignettes', lambda c: c.etiquette,
                   'Étiquette seule, ordre tiré au hasard : codes 1 / D + direction / 0 / ?.')
print(len(v), 'vignettes')
