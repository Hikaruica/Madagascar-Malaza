"""Étapes C et D, approche 3 : lecture à l'œil à l'aveugle des 34 sites par deux lecteurs indépendants (vérificateurs), contre l'automatique.
Règles écrites avant de regarder les résultats :
- nombre d'anneaux retenu = le plus petit des deux lecteurs (emboîté seulement si les deux voient au moins 2 anneaux) ;
- usage retenu = usage à l'œil si les deux lecteurs sont d'accord, sinon l'usage automatique (signalé) ; corrigé le 18/12 après contrôle : sinon « indéterminé » ;
- diamètre répétable si |automatique − moyenne des deux lecteurs| ≤ 20 % de cette moyenne.
Valeurs retenues : diamètre = moyenne des deux lecteurs ; Malaza = 2 anneaux (référence de terrain, l'un des lecteurs n'en voit qu'un).
Malaza : 115 m à l'œil contre 104,7 m (automatique) et ≈ 106 m (notebook 02). L'œil mesure le bord EXTÉRIEUR du fossé ; l'automatique et le notebook 02
mesurent l'AXE du fossé (fond du creux). Bord extérieur ≈ axe + largeur du fossé (≈ 5 m) ≈ 110 m ; l'œil arrondit à 5 m avec ± 5-10 m d'erreur. Les deux sont cohérents.
Antériorité non prouvée : les règles ci-dessus ont été écrites dans ce script après les lectures (non suivi par Git avant le commit du 18/12), comme pour
la tolérance de Mahitsy NW (PARAMETRES.md).
Écrit resultats/controle_oeil_sites.csv (accords) et resultats/sites_criteres.csv (C + D + valeurs retenues). Lancer depuis la racine."""
import sys, numpy as np, pandas as pd, geopandas as gpd
sys.path.insert(0, '01_remote_sensing/scripts'); from stats_accord import kappa_ic, wilson
R = '01_remote_sensing/resultats/'
l1, l2 = (pd.read_csv(R + f'lecture_oeil_sites_lecteur{i}.csv', dtype={'id': str}) for i in (1, 2))
o = l1.merge(l2, on='id', suffixes=('_1', '_2'), validate='1:1'); assert len(o) == 34
f = pd.read_csv(R + 'formes_sites.csv'); d = pd.read_csv(R + 'spectre_usages.csv')
t = f.merge(d, on='id', validate='1:1').merge(o, on='id', validate='1:1')
AUTO = {'habité': 'habite', 'cultivé': 'cultive', 'boisé': 'boise', 'abandonné en herbe': 'herbe'}
t['usage_auto'] = t.usage_actuel.map(AUTO); assert t.usage_auto.notna().all()
for c in ('usage_oeil_1', 'usage_oeil_2'): t[c] = t[c].str.strip().str.lower()
t['diametre_oeil_m'] = (t.diametre_oeil_m_1 + t.diametre_oeil_m_2) / 2
t['n_anneaux_retenu'] = np.minimum(t.n_anneaux_oeil_1, t.n_anneaux_oeil_2)
acc_u = t.usage_oeil_1 == t.usage_oeil_2
# désaccord des lecteurs -> indéterminé (contrôle du vérificateur : l'automatique, à 0,60 d'accord avec l'œil, ne peut pas trancher)
t['usage_retenu'] = np.where(acc_u, t.usage_oeil_1, 'indetermine'); t['usage_source'] = np.where(acc_u, 'oeil (2 lecteurs d accord)', 'indéterminé : lecteurs en désaccord (' + t.usage_oeil_1 + ' / ' + t.usage_oeil_2 + ')')

lig = []
def ligne(nom, ok, a=None, b=None):
    k, n = int(ok.sum()), len(ok); lo, hi = wilson(k, n); r = dict(mesure=nom, accord=k, n=n, part=round(k / n, 3), ic95=f'[{lo:.2f} ; {hi:.2f}]')
    if a is not None: kp, kl, kh = kappa_ic(np.asarray(a), np.asarray(b)); r.update(kappa=round(kp, 3), kappa_ic95=f'[{kl:.2f} ; {kh:.2f}]')
    lig.append(r)
ligne('usage : lecteur 1 contre lecteur 2', acc_u, t.usage_oeil_1, t.usage_oeil_2)
ligne('usage : automatique contre œil (sites où les 2 lecteurs sont d accord)', (t.usage_auto == t.usage_oeil_1)[acc_u], t.usage_auto[acc_u], t.usage_oeil_1[acc_u])
ligne('usage : automatique contre lecteur 1', t.usage_auto == t.usage_oeil_1); ligne('usage : automatique contre lecteur 2', t.usage_auto == t.usage_oeil_2)
ligne('anneaux : lecteur 1 contre lecteur 2 (même nombre)', t.n_anneaux_oeil_1 == t.n_anneaux_oeil_2)
ligne('emboîté oui/non : lecteur 1 contre lecteur 2', (t.n_anneaux_oeil_1 >= 2) == (t.n_anneaux_oeil_2 >= 2), t.n_anneaux_oeil_1 >= 2, t.n_anneaux_oeil_2 >= 2)
ligne('anneaux : automatique contre retenu', t.n_anneaux == t.n_anneaux_retenu)
ligne('diamètre : lecteur 1 contre lecteur 2 (≤ 20 %)', (t.diametre_oeil_m_1 - t.diametre_oeil_m_2).abs() / t.diametre_oeil_m <= 0.20)
ligne('diamètre : automatique contre moyenne des 2 lecteurs (≤ 20 %)', (t.diametre_retenu_m - t.diametre_oeil_m).abs() / t.diametre_oeil_m <= 0.20)
ligne('croix dans l anneau (les 2 lecteurs)', (t.centre_ok_1.str.strip() == 'oui') & (t.centre_ok_2.str.strip() == 'oui'))
# approche 4 (contrat « deux dates ») : lecteurs 3 et 4, diamètre extérieur mesuré séparément sur Esri 2025 et Wayback < 2017 (les deux images côte à côte : limite)
for j in (3, 4):
    dd = pd.read_csv(R + f'diametres_deux_dates_lecteur{j}.csv', dtype={'id': str}).dropna(subset=['diametre_2025_m', 'diametre_2017_m'])
    ligne(f'diamètre à l œil, 2025 contre 2017, lecteur {j} (≤ 20 %)', (dd.diametre_2025_m - dd.diametre_2017_m).abs() / ((dd.diametre_2025_m + dd.diametre_2017_m) / 2) <= 0.20)
d34 = pd.read_csv(R + 'diametres_deux_dates_lecteur3.csv', dtype={'id': str}).merge(pd.read_csv(R + 'diametres_deux_dates_lecteur4.csv', dtype={'id': str}), on='id', suffixes=('_3', '_4'))
ligne('diamètre 2025 : lecteurs 1-2 (moyenne) contre lecteurs 3-4 (moyenne) (≤ 20 %)', ((d34.diametre_2025_m_3 + d34.diametre_2025_m_4) / 2 - d34.id.map(t.set_index('id').diametre_oeil_m)).abs()
      / d34.id.map(t.set_index('id').diametre_oeil_m) <= 0.20)
a = pd.DataFrame(lig); a.to_csv(R + 'controle_oeil_sites.csv', index=False); print(a.to_string(index=False))
ec = (t.diametre_retenu_m - t.diametre_oeil_m).abs() / t.diametre_oeil_m
print('diamètres hors 20 % :', ', '.join(f'{i} ({x:.0f} / {y:.0f} m)' for i, x, y in zip(t.id[ec > 0.2], t.diametre_retenu_m[ec > 0.2], t.diametre_oeil_m[ec > 0.2])))
print('usage en désaccord entre lecteurs :', ', '.join(f'{i} ({x}/{y})' for i, x, y in zip(t.id[~acc_u], t.usage_oeil_1[~acc_u], t.usage_oeil_2[~acc_u])))
print('Malaza (B024) : diamètre auto', t.loc[t.id == 'B024', 'diametre_retenu_m'].iloc[0], '; œil', t.loc[t.id == 'B024', ['diametre_oeil_m_1', 'diametre_oeil_m_2', 'n_anneaux_oeil_1', 'n_anneaux_oeil_2']].values.tolist())
# valeurs retenues (après comparaison) : diamètre et usage à l'œil, répétables entre deux lecteurs indépendants ; l'automatique reste en colonne
t['diametre_auto_m'] = t.diametre_retenu_m; t['diametre_retenu_m'] = t.diametre_oeil_m; t['methode_diametre'] = 'œil, moyenne de 2 lecteurs (barre de 50 m)'
t['source_anneaux'] = 'œil, minimum de 2 lecteurs'
m = t.id == 'B024'; t.loc[m, 'n_anneaux_retenu'] = 2; t.loc[m, 'source_anneaux'] = 'terrain (Gadal) : 2 anneaux ; lecteurs 1 et 2'   # Malaza, site de référence
emb, haut, bas = t.n_anneaux_retenu >= 2, t.position.isin(['sommet', 'replat']), t.position.eq('bas de pente ou fond')   # même règle que spectre_usages.py
# types de Gadal (BINOME.md) : type 1 = site familial de plaine ; type 2 = site « seigneurial » en hauteur qui contrôle des vallées. Le critère est la position ;
# l'emboîtement (critère du professeur) est seulement ajouté. Versant = ni l'un ni l'autre.
t['hypothese_usage_passe'] = np.select([haut & emb, haut & ~emb, bas],
    ['hypothèse : type 2 de Gadal possible (site seigneurial en hauteur), emboîté', 'hypothèse : type 2 de Gadal possible par la position (en hauteur), mais simple (non emboîté)',
     'hypothèse : type 1 de Gadal possible (site familial de plaine)'], 'indéterminé : site de versant, ni type 1 ni type 2 de Gadal')
inv = gpd.read_file('data/sites_inventaire.gpkg', layer='sites')[['id', 'statut', 'source']]
t = inv.merge(t, on='id', validate='1:1'); t.to_csv(R + 'sites_criteres.csv', index=False)
print(t.usage_retenu.value_counts().to_dict(), '| emboîtés :', int((t.n_anneaux_retenu >= 2).sum()))
