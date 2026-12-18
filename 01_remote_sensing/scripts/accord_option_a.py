"""Option (a) : accord Lou / vérificateur sur 44 vignettes (29 à confirmer + 15 « 1 » au hasard), puis comparaison avec la 1re lecture de l'agent."""
import sys, pandas as pd, geopandas as gpd
sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "scripts")
from stats_accord import kappa_ic, wilson
R = '01_remote_sensing/resultats/'
norm = lambda s: s.fillna('').astype(str).str.strip().str.upper()
lou = pd.read_csv(R + '2_LOU_A_REMPLIR_option_a.csv', dtype=str)
ver = pd.read_csv(R + 'lecture_verificateur_option_a.csv', dtype=str)
cle = pd.read_csv(R + 'cle_planche_option_a.csv', dtype=str)
agent = gpd.read_file('data/sites_candidats.gpkg')[['id', 'lecture_agent', 'source']]
t = (lou[['etiquette', 'code']].rename(columns={'code': 'lou'}).merge(ver[['etiquette', 'code']].rename(columns={'code': 'ver'}), on='etiquette', validate='1:1')
     .merge(cle, on='etiquette', validate='1:1').merge(agent, on='id', validate='1:1'))
t['lou'], t['ver'] = norm(t.lou), norm(t.ver)
assert len(t) == 44 and t.lou.ne('').all() and t.ver.ne('').all()

print(pd.crosstab(t.lou, t.ver, margins=True, rownames=['Lou'], colnames=['vérificateur']))
res = []
for nom, m in [('4 codes, 44 vignettes', t.lou.notna()), ('« ? » exclus', (t.lou != '?') & (t.ver != '?'))]:
    s = t[m]; k, lo, hi = kappa_ic(s.lou.values, s.ver.values); n_acc = int((s.lou == s.ver).sum()); a, b = wilson(n_acc, len(s))
    res.append(dict(comparaison=nom, n=len(s), accord=n_acc, accord_brut=round(n_acc / len(s), 3), accord_ic95=f'[{a:.2f} ; {b:.2f}]',
                    kappa=round(k, 3), kappa_ic95=f'[{lo:.2f} ; {hi:.2f}]'))
print(pd.DataFrame(res).to_string(index=False)); pd.DataFrame(res).to_csv(R + 'accord_option_a.csv', index=False)

# verdict commun = les deux lecteurs d'accord (hors « ? ») ; sinon « à trancher »
t['verdict_commun'] = t.lou.where((t.lou == t.ver) & (t.lou != '?'), 'à trancher')
print('\n1re lecture de l\'agent -> verdict commun des deux lecteurs')
print(pd.crosstab(t.lecture_agent, t.verdict_commun, margins=True))
uns = t[t.lecture_agent == '1']; ok = uns[uns.verdict_commun != 'à trancher']; k1 = int((ok.verdict_commun == '1').sum())
a, b = wilson(k1, len(ok))
print(f"\n« 1 » de l'agent confirmés par les deux lecteurs : {k1}/{len(ok)} = {k1 / len(ok):.2f} [{a:.2f} ; {b:.2f}] ({len(uns) - len(ok)} à trancher)")
t.to_csv(R + 'comparaison_option_a.csv', index=False)
print('à trancher :', t.loc[t.verdict_commun == 'à trancher', ['etiquette', 'id', 'lecture_agent', 'lou', 'ver']].to_string(index=False))
