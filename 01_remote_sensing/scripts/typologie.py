"""Étape E : typologie des sites. Usage : python typologie.py [forme | forme_relief]   (lancer depuis la racine).
- `forme` (RETENUE, approche 2, 18/12) : variables de forme seulement : log(diamètre), nombre d'anneaux (lus à l'œil), largeur du fossé, nombre d'entrées.
  Le relief (TPI, dénivelé, distance à la rizière) sert ensuite à DÉCRIRE les groupes, pas à les faire (règle 4 lue strictement, contrôle du vérificateur).
- `forme_relief` (approche 1) : mêmes variables + TPI, log(1 + distance à la rizière), dénivelé ; gardée pour comparaison.
Variables centrées-réduites. CAH de Ward, k de 2 à 6 choisi par l'indice de silhouette ; k-means pour comparer.
Stabilité (contrat ≥ 80 %) : part des sites dans le même groupe (étiquettes appariées, méthode hongroise) entre la CAH et
  (1) k-means, 20 graines ; (2) CAH sur 200 tirages bootstrap des sites (graine 0) ; (3) CAH sans une variable à la fois.
Groupes nommés A, B… (A = le plus nombreux), pour ne pas les confondre avec les types 1 et 2 de Gadal."""
import sys, string, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, fcluster, dendrogram
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA
R, F = '01_remote_sensing/resultats/', '01_remote_sensing/figures/'
VAR = sys.argv[1] if len(sys.argv) > 1 else 'forme'; suf = '' if VAR == 'forme' else '_' + VAR
t = pd.read_csv(R + 'sites_criteres.csv')
V = {'log_diametre': np.log(t.diametre_retenu_m), 'n_anneaux': t.n_anneaux_retenu, 'largeur_fosse_m': t.largeur_fosse_m, 'n_entrees': t.n_entrees}
if VAR == 'forme_relief': V |= {'tpi_m': t.tpi_m, 'log_dist_riziere': np.log1p(t.dist_riziere_m), 'denivele_riziere_m': t.denivele_riziere_m}
X = pd.DataFrame(V); manq = X.isna().sum(); X = X.fillna(X.median())          # valeur manquante -> médiane, signalée
Z = ((X - X.mean()) / X.std(ddof=0)).values
assert len(t) >= 8, 'moins de 8 sites : typologie par règles'

def cah(Z, k): return fcluster(linkage(Z, 'ward'), k, 'maxclust')
def accord(a, b):
    """Part des sites dans le même groupe après appariement optimal des étiquettes."""
    ua, ub = np.unique(a), np.unique(b); M = np.array([[np.sum((a == i) & (b == j)) for j in ub] for i in ua])
    r, c = linear_sum_assignment(-M); return M[r, c].sum() / len(a)
assert accord(np.array([1, 1, 2, 2]), np.array([5, 5, 3, 3])) == 1.0 and accord(np.array([1, 1, 2, 2]), np.array([1, 2, 1, 2])) == 0.5

sil = {k: silhouette_score(Z, cah(Z, k)) for k in range(2, 7)}; k = max(sil, key=sil.get); g0 = cah(Z, k)
km = [KMeans(k, n_init=10, random_state=s).fit_predict(Z) for s in range(20)]; a_km = [accord(g0, x) for x in km]
rng = np.random.default_rng(0); a_bs = []
for _ in range(200):                                                         # bootstrap : CAH refaite sur un tirage, tous les sites reclassés au centre le plus proche
    i = rng.choice(len(Z), len(Z)); c = pd.DataFrame(Z[i]).groupby(cah(Z[i], k)).mean().values
    a_bs.append(accord(g0, np.argmin(((Z[:, None] - c[None]) ** 2).sum(-1), 1)))
a_var = {v: accord(g0, cah(np.delete(Z, j, 1), k)) for j, v in enumerate(X.columns)} if Z.shape[1] > 2 else {}
nom = {j: string.ascii_uppercase[r] for r, j in enumerate(pd.Series(g0).value_counts().index)}   # A = groupe le plus nombreux
g = np.array([nom[j] for j in g0]); t['type_site'] = g
haut = t.position.isin(['sommet', 'replat'])
desc = (t.assign(g=g).groupby('g').agg(n=('id', 'size'), diametre_m=('diametre_retenu_m', 'median'), largeur_fosse_m=('largeur_fosse_m', 'median'),
        n_entrees=('n_entrees', 'median'), tpi_m=('tpi_m', 'median'), dist_riziere_m=('dist_riziere_m', 'median'), denivele_riziere_m=('denivele_riziere_m', 'median'))
        .round(1))
desc['emboites'] = t.groupby(g).n_anneaux_retenu.apply(lambda s: f'{(s >= 2).sum()}/{len(s)}')
desc['en_hauteur'] = haut.groupby(g).apply(lambda s: f'{s.sum()}/{len(s)}')      # sommet ou replat = position du type 2 de Gadal
desc['usage_retenu'] = t.groupby(g).usage_retenu.agg(lambda s: ' ; '.join(f'{u} {n}' for u, n in s.value_counts().items()))
desc['sites'] = t.groupby(g).id.agg(' '.join)
res = dict(variables=VAR, n_sites=len(t), k=k, silhouette=round(sil[k], 3), silhouettes=' ; '.join(f'k={a}: {b:.2f}' for a, b in sil.items()),
           stab_kmeans_mediane=round(np.median(a_km), 3), stab_kmeans_min=round(min(a_km), 3), stab_bootstrap_mediane=round(np.median(a_bs), 3),
           stab_bootstrap_p05=round(np.percentile(a_bs, 5), 3), stab_sans_une_variable_min=round(min(a_var.values()), 3) if a_var else np.nan,
           variable_la_plus_influente=min(a_var, key=a_var.get) if a_var else '', valeurs_manquantes=' ; '.join(f'{v} {n}' for v, n in manq.items() if n))
if VAR == 'forme_relief':                                                  # comparaison avec la typologie retenue
    ret = pd.read_csv(R + 'typologie.csv'); res['accord_avec_typologie_forme'] = round(accord(ret.set_index('id').type_site.reindex(t.id).values, g), 3)
print(pd.Series(res).to_string()); print(desc.drop(columns='sites').to_string())
pd.DataFrame([res]).to_csv(R + f'typologie_stabilite{suf}.csv', index=False); desc.to_csv(R + f'typologie_groupes{suf}.csv')
t[['id', 'statut', 'type_site', 'diametre_retenu_m', 'n_anneaux_retenu', 'position', 'usage_retenu', 'source']].to_csv(R + f'typologie{suf}.csv', index=False)

# figure (A4 : 2 panneaux, textes ≥ 9 pt) ; couleurs Okabe-Ito, lisibles par un daltonien
C = dict(zip(string.ascii_uppercase, ['#0072B2', '#E69F00', '#009E73', '#CC79A7', '#56B4E9', '#D55E00']))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.7, 6.2))
dendrogram(linkage(Z, 'ward'), labels=list(t.id), ax=a1, color_threshold=0, above_threshold_color='grey', leaf_font_size=9, leaf_rotation=90)
for lab in a1.get_xticklabels(): lab.set_color(C[g[list(t.id).index(lab.get_text())]]); lab.set_fontweight('bold')   # couleur de l'étiquette = groupe
a1.set_title(f'Classification hiérarchique (Ward) : {k} groupes\n(couleur de l\'étiquette = groupe)', fontsize=11); a1.set_ylabel('Distance de Ward (variables centrées-réduites, sans unité)', fontsize=10)
p = PCA(2).fit(Z); P = p.transform(Z)
NOMS = {'log_diametre': 'diamètre', 'n_anneaux': 'anneaux', 'largeur_fosse_m': 'largeur du fossé', 'n_entrees': 'entrées', 'tpi_m': 'TPI',
        'log_dist_riziere': 'distance à la rizière', 'denivele_riziere_m': 'dénivelé'}
def axe(j):                                                                 # sens de la composante : ses deux variables les plus lourdes
    w = pd.Series(p.components_[j], X.columns); top = w.abs().sort_values(ascending=False).index[:2]
    return f'Composante {j + 1} ({p.explained_variance_ratio_[j]:.0%}) : ' + ', '.join(f'{NOMS[v]} {"+" if w[v] > 0 else "−"}' for v in top)
for n in sorted(set(g)):
    m = g == n; a2.scatter(P[m, 0], P[m, 1], c=C[n], s=70, marker='os^Dv<'[ord(n) - 65], label=f'groupe {n} (n = {m.sum()})', edgecolor='k')
for i, (x, y) in enumerate(P):                                           # seul le plus petit groupe est nommé (tous les noms sont sur le dendrogramme)
    if g[i] == min(set(g), key=list(g).count): a2.annotate(t.id[i], (x, y), fontsize=9, xytext=(5, 5), textcoords='offset points')
a2.set_xlabel(axe(0), fontsize=10); a2.set_ylabel(axe(1), fontsize=10)
a2.legend(title=f'silhouette = {sil[k]:.2f}', fontsize=9); a2.set_title('Sites dans le plan des deux premières composantes', fontsize=11)
titre = 'forme seule (relief utilisé ensuite pour décrire)' if VAR == 'forme' else 'forme et relief (comparaison)'
fig.suptitle(f'Typologie des {len(t)} sites à fossés confirmés autour de Malaza – {titre}', fontsize=12)
src = ('Variables : diamètre et nombre d\'anneaux lus à l\'œil (2 lecteurs), largeur du fossé et entrées mesurées sur Esri World Imagery (24/05/2025, 1 m)'
       + (' ; TPI et dénivelé : Copernicus GLO-30 (2024) ; distance à la rizière : carte RF Sentinel-2 (2022-2025).' if VAR != 'forme' else '.'))
fig.text(0.01, 0.01, src, fontsize=8.5, wrap=True)
fig.tight_layout(rect=(0, 0.04, 1, 0.94)); fig.savefig(F + f'typologie_sites{suf}.png', dpi=150)

# étape H sur le groupe B (Lou, 19/12) : la composition de B change-t-elle avec les choix qui la décident ?
if VAR == 'forme':
    petit = min(set(g), key=list(g).count); ref_b = set(t.id[g == petit])
    def groupes(diam, ann, deux=False):
        X2 = pd.DataFrame({'log_diametre': np.log(diam), 'n_anneaux': ann, 'largeur_fosse_m': t.largeur_fosse_m, 'n_entrees': t.n_entrees})
        X2 = X2[['log_diametre', 'n_anneaux']] if deux else X2.fillna(X2.median())
        Z2 = ((X2 - X2.mean()) / X2.std(ddof=0)).values; g2 = cah(Z2, k); return g2, silhouette_score(Z2, g2)
    acc = t.forme_anneaux.str.contains('accolé')
    ann_max = np.where(acc, t.n_anneaux_retenu, np.maximum(t.n_anneaux_oeil_1, t.n_anneaux_oeil_2)); ann_max[t.id == 'B024'] = 2
    VARIANTES = {'retenue (œil, minimum des 2 lecteurs)': (t.diametre_retenu_m, t.n_anneaux_retenu),
                 'anneaux = maximum des 2 lecteurs': (t.diametre_retenu_m, ann_max),
                 'diamètre automatique': (t.diametre_auto_m.fillna(t.diametre_retenu_m), t.n_anneaux_retenu),
                 'diamètre × 0,8 pour les sites emboîtés': (t.diametre_retenu_m * np.where(t.n_anneaux_retenu >= 2, 0.8, 1), t.n_anneaux_retenu),
                 'diamètre × 1,2 pour les sites simples': (t.diametre_retenu_m * np.where(t.n_anneaux_retenu >= 2, 1, 1.2), t.n_anneaux_retenu)}
    VARIANTES['sans largeur ni entrées (vides pour 13 sites, remplacés par la médiane ailleurs)'] = (t.diametre_retenu_m, t.n_anneaux_retenu, True)
    lig = []
    for nomv, (dm, an, *dx) in VARIANTES.items():
        g2, s2 = groupes(dm, an, *dx); b2 = set(t.id[g2 == min(set(g2), key=list(g2).count)])
        lig.append(dict(variante=nomv, k=k, silhouette=round(s2, 3), groupe_b=' '.join(sorted(b2)), n_b=len(b2), accord_avec_retenue=round(accord(g0, g2), 3),
                        groupe_b_inchange='oui' if b2 == ref_b else 'non'))
    sb = pd.DataFrame(lig); sb.to_csv(R + 'sensibilite_groupe_b.csv', index=False); print(sb.to_string(index=False))
