"""Étape H, sensibilité de la carte des rizières (zone 6 × 6 km) à ±20 % : règle de Xiao (+0,05 -> +0,04 / +0,06) et seuil de probabilité (0,50 -> 0,40 / 0,60).
Rejoue le notebook 05 (cellules 2, 4, 8, 10, 12, puis l'entraînement final comme la cellule 20) avec la constante de Xiao changée.
Mesure sur les 100 points vérifiés tranchés (resultats/verification_120_points_systeme.csv) : précision brute (non pondérée, la même pour
toutes les variantes, donc comparable entre elles ; le chiffre officiel pondéré de Stehman reste celui du notebook 05) et surface de rizière.
Conclusion inchangée si la surface reste dans l'IC validé [732 ; 971] ha et la précision brute ≥ 0,80. Lancer depuis 01_remote_sensing/."""
import json, numpy as np, pandas as pd
nb = json.load(open('05_rizieres_eau_systeme.ipynb', encoding='utf-8'))['cells']
src = lambda i: ''.join(nb[i]['source'])
assert src(4).count('.add(0.05)') == 1
v = pd.read_csv('resultats/verification_120_points_systeme.csv', encoding='utf-8-sig'); v = v[v.reference_calcul != '?']
assert len(v) == 100
lignes = []
for XIAO in (0.04, 0.05, 0.06):
    g = {}
    for i in (2,): exec(src(i), g)
    exec(src(4).replace('.add(0.05)', f'.add({XIAO})'), g)
    for i in (8, 10, 12): exec(src(i), g)
    ech = v[['x_utm', 'y_utm']]
    final = g['entrainer'](g['loin_anciens'] & g['loin_de'](pd.read_csv('resultats/verification_120_points_systeme.csv', encoding='utf-8-sig')[['x_utm', 'y_utm']].values))
    T = g['T']; l = ((T.f - v.y_utm) / 10).astype(int).values; c = ((v.x_utm - T.c) / 10).astype(int).values
    for s in ((0.40, 0.50, 0.60) if XIAO == 0.05 else (final['seuil'],)):
        carte = (final['proba'] >= s) & g['complet']
        ok = (carte[l, c] == (v.reference_calcul == 'riziere').values).mean()
        lignes.append(dict(reglage='règle de Xiao (LSWI + k ≥ EVI)' if XIAO != 0.05 else ('seuil de probabilité rizière' if s != final['seuil'] else 'référence'),
                           valeur=f'k = {XIAO}, seuil {s}', etiquettes_riz_sures_ha=round(g['riz_sure'].sum() / 100, 1), seuil_cv=final['seuil'],
                           surface_riziere_ha=round(carte.sum() / 100, 1), precision_brute_100_points=round(ok, 3),
                           conclusion_inchangee=bool(732 <= carte.sum() / 100 <= 971 and ok >= 0.80)))
        print(lignes[-1], flush=True)
pd.DataFrame(lignes).to_csv('resultats/sensibilite_rizieres.csv', index=False)
