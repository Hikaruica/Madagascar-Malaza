"""Outils communs de la P2 (organisation territoriale des sites à fossés autour de Malaza).

Tout est en UTM 38S (EPSG:32738). Grille de calcul : celle du MNT Copernicus GLO-30 (30 m, 241 x 241,
déborde de 600 m autour de la zone de 6 x 6 km). La carte des rizières (10 m) est ramenée à cette grille
en part de rizière par cellule.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask, shapes
from rasterio.warp import reproject, Resampling
from scipy.ndimage import distance_transform_edt, convolve, map_coordinates
from shapely.geometry import shape, LineString, Point
from skimage.graph import MCP_Geometric

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / 'data'
SORTIE = Path(__file__).resolve().parent
EPSG = 32738
MNT = DATA / 'rasters_p1/MNT_altitude_GLO30_systeme.tif'
RIZ = DATA / 'rasters_p1/riziere_rf_optique_systeme.tif'
OKABE = ['#E69F00', '#56B4E9', '#009E73', '#F0E442', '#0072B2', '#D55E00', '#CC79A7', '#000000']   # couleurs lisibles par les daltoniens
SOURCES = 'Sources : inventaire P1 (Esri World Imagery 2025), Copernicus DEM GLO-30 (2024), rizières RF Sentinel-2 2022-2025 (P1)'


def charger():
    """Charge toutes les couches et vérifie qu'elles sont en EPSG:32738."""
    d = {}
    d['sites'] = gpd.read_file(DATA / 'sites_inventaire.gpkg', layer='sites')
    d['possibles'] = gpd.read_file(DATA / 'sites_inventaire.gpkg', layer='possibles')
    d['zone'] = gpd.read_file(DATA / 'zone_systeme.geojson')
    osm = gpd.read_file(DATA / 'osm_rizieres_eau_systeme.gpkg')
    d['osm_eau'] = osm[osm.waterway.isin(['river', 'stream'])]
    d['osm_fosses'] = osm[osm.waterway.eq('ditch')]
    for k in ('sites', 'possibles', 'zone', 'osm_eau'):
        assert d[k].crs.to_epsg() == EPSG, f'{k} pas en EPSG:{EPSG}'
    with rasterio.open(MNT) as r:
        assert r.crs.to_epsg() == EPSG
        d['z'] = r.read(1).astype('float64'); d['T'] = r.transform; d['res'] = r.res[0]; d['profil'] = r.profile
    with rasterio.open(RIZ) as r:
        assert r.crs.to_epsg() == EPSG
        d['riz10'] = r.read(1); d['T10'] = r.transform
    # part de rizière par cellule de 30 m (moyenne des pixels de 10 m ; hors de la zone = NaN)
    src = np.where(d['riz10'] == 255, np.nan, (d['riz10'] == 1).astype('float32'))
    fr = np.full(d['z'].shape, np.nan, 'float32')
    reproject(src, fr, src_transform=d['T10'], dst_transform=d['T'], src_crs=EPSG, dst_crs=EPSG,
              resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
    d['fr_riz'] = fr
    d['in_zone'] = geometry_mask(d['zone'].geometry, d['z'].shape, d['T'], invert=True, all_touched=False)
    d['fr_riz'][~d['in_zone']] = np.nan
    gy, gx = np.gradient(d['z'], d['res'])
    d['pente'] = np.degrees(np.arctan(np.hypot(gx, gy)))
    d['tpi'] = tpi(d['z'], d['res'])
    d['position'] = position(d['tpi'], d['pente'])
    return d


def tpi(z, res):
    """TPI de la P1 : altitude − moyenne de la couronne de 150 à 500 m (même noyau que formes_sites.py)."""
    yy, xx = np.mgrid[-17:18, -17:18] * res
    k = ((np.hypot(xx, yy) >= 150) & (np.hypot(xx, yy) <= 500)).astype(float)
    return z - convolve(z, k / k.sum(), mode='nearest')


def position(t, pente, seuil=5.0):
    """Règle de la P1 : TPI > +5 m sommet ; < −5 m bas de pente ou fond ; sinon replat (pente < 5°) ou versant."""
    return np.where(t > seuil, 'sommet', np.where(t < -seuil, 'bas de pente ou fond', np.where(pente < 5, 'replat', 'versant')))


def lc(d, x, y):
    """Ligne et colonne (entières) de la grille de 30 m pour des coordonnées x, y."""
    c, l = ~d['T'] * (np.asarray(x, float), np.asarray(y, float))
    return np.floor(l).astype(int), np.floor(c).astype(int)


def relief_points(d, x, y):
    """Altitude, pente, TPI, position, distance et dénivelé à la rizière la plus proche (même calcul que la P1,
    qui mesure au centre de l'anneau : passer x_centre, y_centre pour les sites)."""
    if 'dist10' not in d:
        d['dist10'], d['idx10'] = distance_transform_edt(d['riz10'] != 1, return_indices=True)
    l, c = lc(d, x, y)
    cr, lr = ~d['T10'] * (np.asarray(x, float), np.asarray(y, float)); cr, lr = np.floor(cr).astype(int), np.floor(lr).astype(int)
    iy, ix = d['idx10'][0][lr, cr], d['idx10'][1][lr, cr]
    xr, yr = d['T10'] * (ix + 0.5, iy + 0.5)
    lz, cz = lc(d, xr, yr)
    return pd.DataFrame(dict(altitude_m=d['z'][l, c], pente_deg=d['pente'][l, c], tpi_m=d['tpi'][l, c],
                             position=d['position'][l, c], dist_riziere_m=d['dist10'][lr, cr] * 10,
                             denivele_riziere_m=d['z'][l, c] - d['z'][lz, cz]))


# ---------------------------------------------------------------- hydrologie
DIRMAP = (64, 128, 1, 2, 4, 8, 16, 32)            # N, NE, E, SE, S, SO, O, NO (codage D8 de pysheds)
PAS = {64: (-1, 0), 128: (-1, 1), 1: (0, 1), 2: (1, 1), 4: (1, 0), 8: (1, -1), 16: (0, -1), 32: (-1, -1)}


def ecoulement(d):
    """Directions d'écoulement D8 et surface drainée (km²) sur le MNT corrigé (cuvettes comblées, replats résolus)."""
    from pysheds.grid import Grid
    g = Grid.from_raster(str(MNT)); dem = g.read_raster(str(MNT))
    dem2 = g.resolve_flats(g.fill_depressions(g.fill_pits(dem)))
    fd = np.asarray(g.flowdir(dem2, dirmap=DIRMAP)); d['z_corrige'] = np.asarray(dem2, float)
    dr = np.zeros(fd.shape, int); dc = np.zeros(fd.shape, int)
    for k, (a, b) in PAS.items():
        dr[fd == k], dc[fd == k] = a, b
    ok = np.isin(fd, list(PAS))
    rr, cc = np.indices(fd.shape); rd, cd = rr + dr, cc + dc
    ok &= (rd >= 0) & (rd < fd.shape[0]) & (cd >= 0) & (cd < fd.shape[1])
    d['aval'] = np.where(ok, rd * fd.shape[1] + cd, -1).ravel()   # cellule aval (indice à plat), −1 = sort de la grille
    acc = np.ones(fd.size)                                         # chaque cellule draine d'abord sa propre surface
    for u in np.argsort(-d['z_corrige'].ravel(), kind='stable'):   # du plus haut au plus bas : l'amont est fini avant l'aval
        if d['aval'][u] >= 0:
            acc[d['aval'][u]] += acc[u]
    d['acc'] = acc.reshape(fd.shape) * d['res'] ** 2 / 1e6        # surface drainée en km²


def vallees(d, seuil_km2=0.25):
    """Talwegs (surface drainée ≥ seuil) et vallées : une vallée = un talweg de sa tête jusqu'à sa confluence avec
    un talweg plus grand (à chaque confluence, la branche qui draine le plus continue la vallée). Chaque cellule
    est rattachée à la vallée du talweg où elle s'écoule. Renvoie (label du talweg, label de la vallée, têtes)."""
    acc = d['acc'].ravel(); aval = d['aval']; n = acc.size
    riv = acc >= seuil_km2
    val = np.full(n, -1); meilleur = np.full(n, -1.0); val_amont = np.full(n, -1); tetes = []
    for u in np.argsort(acc, kind='stable'):              # de l'amont vers l'aval
        if not riv[u]:
            continue
        if val_amont[u] < 0:                              # aucun talweg en amont : tête de talweg
            val[u] = len(tetes); tetes.append(u)
        else:
            val[u] = val_amont[u]
        a = aval[u]
        if a >= 0 and acc[u] > meilleur[a]:
            meilleur[a], val_amont[a] = acc[u], val[u]
    bv = val.copy()
    for u in np.argsort(-acc, kind='stable'):             # de l'aval vers l'amont : chaque cellule hérite de son aval
        if bv[u] < 0 and aval[u] >= 0:
            bv[u] = bv[aval[u]]
    sh = d['z'].shape
    return val.reshape(sh), bv.reshape(sh), np.array(tetes)


def table_vallees(d, val, bv, tetes):
    """Une ligne par vallée : longueur du talweg, surface drainée à l'exutoire, rizière (ha) dans la zone, tête."""
    fr = np.nan_to_num(d['fr_riz']) * d['res'] ** 2 / 1e4
    ids = np.arange(len(tetes))
    riz = np.bincount(bv[bv >= 0].ravel(), weights=fr[bv >= 0].ravel(), minlength=len(ids))
    lg = np.bincount(val[val >= 0].ravel(), minlength=len(ids)) * d['res']
    accmax = pd.Series(d['acc'][val >= 0]).groupby(val[val >= 0]).max().reindex(ids).values
    tl, tc = np.unravel_index(tetes, d['z'].shape)
    xt, yt = d['T'] * (tc + 0.5, tl + 0.5)
    return pd.DataFrame(dict(vallee=ids, longueur_talweg_m=lg, surface_drainee_km2=accmax.round(3),
                             riziere_ha=riz.round(2), x_tete=xt, y_tete=yt, alt_tete_m=d['z'][tl, tc].round(1),
                             tete_dans_zone=d['in_zone'][tl, tc]))


def talwegs_lignes(d, val):
    """Talwegs en lignes (un segment par cellule vers sa cellule aval), regroupés par vallée."""
    sh = d['z'].shape; segs = []
    for u in np.flatnonzero(val.ravel() >= 0):
        a = d['aval'][u]
        if a < 0:
            continue
        (l0, c0), (l1, c1) = np.unravel_index(u, sh), np.unravel_index(a, sh)
        segs.append((val.ravel()[u], LineString([d['T'] * (c0 + .5, l0 + .5), d['T'] * (c1 + .5, l1 + .5)])))
    g = gpd.GeoDataFrame(segs, columns=['vallee', 'geometry'], crs=EPSG)
    return g.dissolve('vallee').reset_index()


def polygones(d, lab, nom='vallee'):
    """Vectorise un raster d'étiquettes entières (−1 ignoré)."""
    geoms = [(shape(s), int(v)) for s, v in shapes(lab.astype('int32'), mask=lab >= 0, transform=d['T'])]
    return gpd.GeoDataFrame({nom: [v for _, v in geoms]}, geometry=[g for g, _ in geoms], crs=EPSG).dissolve(nom).reset_index()


# ---------------------------------------------------------------- visibilité et temps de marche
def visibilite(d, x, y, h_obs=1.6, h_cible=0.0, rmax=2000.0, pas=30.0):
    """Champ de vision (viewshed) sur le MNT nu : une cellule est visible si la ligne de visée qui part de l'œil
    (h_obs au-dessus du sol) n'est coupée par aucun relief. Échantillonnage tous les `pas` m le long de la ligne."""
    z, res = d['z'], d['res']
    c0, l0 = ~d['T'] * (x, y); c0, l0 = c0 - .5, l0 - .5
    zo = map_coordinates(z, [[l0], [c0]], order=1)[0] + h_obs
    R = int(rmax / res) + 1
    L, C = np.mgrid[int(l0) - R:int(l0) + R + 2, int(c0) - R:int(c0) + R + 2]
    m = (L >= 0) & (L < z.shape[0]) & (C >= 0) & (C < z.shape[1]) & (np.hypot(L - l0, C - c0) * res <= rmax)
    L, C = L[m], C[m]
    dist = np.hypot(L - l0, C - c0) * res
    N = int(2 * R * res / pas) + 1
    t = np.arange(1, N) / N
    ls = l0 + np.outer(L - l0, t); cs = c0 + np.outer(C - c0, t); ds = np.outer(dist, t)
    zs = map_coordinates(z, [ls.ravel(), cs.ravel()], order=1).reshape(ls.shape)
    pente_max = np.where(ds >= res, (zs - zo) / np.maximum(ds, 1e-6), -np.inf).max(1)
    vis = ((z[L, C] + h_cible - zo) / np.maximum(dist, 1e-6) >= pente_max) | (dist < res)
    out = np.zeros(z.shape, bool); out[L[vis], C[vis]] = True
    return out


def visibilite_enceinte(d, x, y, rayon, n=8, **kw):
    """Vue depuis l'enceinte : union des champs de vision de n points répartis sur le bord (rayon en m).
    On surveille depuis le rempart, pas depuis le centre (au centre d'un sommet bombé, le bas des pentes est caché)."""
    a = np.arange(n) * 2 * np.pi / n
    v = np.zeros(d['z'].shape, bool)
    for xi, yi in zip(x + rayon * np.cos(a), y + rayon * np.sin(a)):
        v |= visibilite(d, xi, yi, **kw)
    return v


def ligne_de_vue(d, x1, y1, x2, y2, h1=1.6, h2=1.6, pas=15.0):
    """Vrai si une personne debout en (x1, y1) voit une personne debout en (x2, y2) (MNT nu)."""
    c1, l1 = ~d['T'] * (x1, y1); c2, l2 = ~d['T'] * (x2, y2)
    L = np.hypot(x2 - x1, y2 - y1); t = np.arange(1, max(int(L / pas), 2)) / max(int(L / pas), 2)
    zs = map_coordinates(d['z'], [l1 - .5 + t * (l2 - l1), c1 - .5 + t * (c2 - c1)], order=1)
    z1, z2 = map_coordinates(d['z'], [[l1 - .5, l2 - .5], [c1 - .5, c2 - .5]], order=1) + (h1, h2)
    return bool(np.all(zs <= z1 + t * (z2 - z1)))


def contexte(d, seuils=(0.1, 0.25, 0.5), seuil_source=0.05):
    """Prépare ce qui sert à mesurer chaque point : vallées pour plusieurs seuils, têtes de talweg (sources
    probables), distance au talweg."""
    if 'acc' not in d:
        ecoulement(d)
    ctx = {'vallees': {}}
    for s in seuils:
        val, bv, te = vallees(d, s)
        ctx['vallees'][s] = (val, bv, table_vallees(d, val, bv, te).set_index('vallee').riziere_ha)
    _, _, te = vallees(d, seuil_source)
    hl, hc = np.unravel_index(te, d['z'].shape)
    hx, hy = d['T'] * (hc + .5, hl + .5)
    ctx['sources'] = np.c_[hx, hy]
    ctx['z_sources'] = d['z'][hl, hc]
    ctx['dist_talweg'] = distance_transform_edt(ctx['vallees'][0.25][0] < 0) * d['res']
    ctx['riz_ha'] = np.nan_to_num(d['fr_riz']) * d['res'] ** 2 / 1e4
    return ctx


# réglages du « contrôle d'une vallée » : (seuil de talweg km², temps de marche min, rizière min de la vallée ha,
# rizière min vue et accessible dans la vallée ha, hauteur de l'œil m). Le premier est le réglage principal.
REGLAGES = [(0.25, 15, 2, 0.5, 1.6),
            (0.1, 15, 2, 0.5, 1.6), (0.5, 15, 2, 0.5, 1.6),          # seuil de talweg
            (0.25, 10, 2, 0.5, 1.6), (0.25, 20, 2, 0.5, 1.6),          # temps de marche
            (0.25, 15, 1, 0.5, 1.6), (0.25, 15, 5, 0.5, 1.6),          # taille d'une vallée rizicole
            (0.25, 15, 2, 0.25, 1.6), (0.25, 15, 2, 1.0, 1.6),         # part vue et accessible
            (0.25, 15, 2, 0.5, 5.0)]                                   # œil à 5 m (tour, rempart)


def nom_reglage(r):
    return f'talweg{r[0]}_t{r[1]}_v{r[2]}_m{r[3]}_h{r[4]}'


def mesures(d, ctx, x, y, rayon):
    """Toutes les mesures d'un point (site ou point aléatoire) dont l'enceinte a ce rayon (m)."""
    l, c = lc(d, [x], [y]); l, c = l[0], c[0]
    vis = {h: visibilite_enceinte(d, x, y, rayon, h_obs=h) for h in (1.6, 5.0)}
    tm = temps_marche(d, x, y)
    R = np.hypot(*np.mgrid[-l:d['z'].shape[0] - l, -c:d['z'].shape[1] - c]) * d['res']
    ds = np.hypot(ctx['sources'][:, 0] - x, ctx['sources'][:, 1] - y); k = ds.argmin()
    rz = ctx['riz_ha']
    out = dict(dist_talweg_m=ctx['dist_talweg'][l, c], dist_source_m=ds.min(),
               denivele_source_m=d['z'][l, c] - ctx['z_sources'][k], n_sources_500m=int((ds <= 500).sum()),
               riz_vue_1km_ha=rz[vis[1.6] & (R <= 1000)].sum(), riz_vue_2km_ha=rz[vis[1.6]].sum(),
               riz_15min_ha=rz[tm <= 15].sum(), part_vue_2km=vis[1.6][R <= 2000].mean())
    for r in REGLAGES:
        val, bv, rv = ctx['vallees'][r[0]]
        m = vis[r[4]] & (tm <= r[1])
        s = pd.Series(rz[m]).groupby(bv[m]).sum()
        ctrl = [int(v) for v in rv.index[rv >= r[2]] if s.get(v, 0) >= r[3]]
        out['n_vallees_' + nom_reglage(r)] = len(ctrl)
        if r == REGLAGES[0]:
            out['vallees_controlees'] = ';'.join(map(str, ctrl))
    return out


def mesurer_tous(d, ctx, x, y, rayons):
    """Relief (règles de la P1) + mesures d'eau, de vue et de contrôle pour une série de points."""
    rel = relief_points(d, x, y)
    m = pd.DataFrame([mesures(d, ctx, a, b, r) for a, b, r in zip(x, y, rayons)])
    return pd.concat([pd.DataFrame(dict(x=x, y=y, rayon_m=rayons)), rel, m], axis=1)


def mesurer_aleatoires(d, ctx, hasard, n=400, lot=25):
    """Mesure n points aléatoires (hasard = 'zone' ou 'hauteur') par lots de 25, en reprenant là où un calcul
    interrompu s'est arrêté (fichier resultats/aleatoires_<hasard>.csv). Graines fixes : 1 (zone), 2 (hauteur),
    3 et 4 pour les rayons des enceintes fictives (tirés parmi ceux des 35 sites)."""
    masque = None if hasard == 'zone' else np.isin(d['position'], ['sommet', 'replat'])
    graine = 1 if hasard == 'zone' else 2
    x, y = points_aleatoires(d, n, masque, graine=graine)
    rayons = np.random.default_rng(graine + 2).choice(d['sites'].diametre_retenu_m.values / 2, n)
    f = SORTIE / f'resultats/aleatoires_{hasard}.csv'
    fait = pd.read_csv(f) if f.exists() else pd.DataFrame()
    for i in range(len(fait), n, lot):
        m = mesurer_tous(d, ctx, x[i:i + lot], y[i:i + lot], rayons[i:i + lot]); m.insert(0, 'hasard', hasard)
        fait = pd.concat([fait, m], ignore_index=True); fait.to_csv(f, index=False)
    return fait


def cout_tobler(d):
    """Secondes par mètre selon la loi de Tobler (1993), rendue symétrique (moyenne montée / descente) :
    v = 6 exp(−3,5 |s + 0,05|) km/h, s = pente (tangente)."""
    s = np.tan(np.radians(d['pente']))
    v = 0.5 * (6 * np.exp(-3.5 * np.abs(s + 0.05)) + 6 * np.exp(-3.5 * np.abs(-s + 0.05)))
    return 3.6 / v


def temps_marche(d, x, y):
    """Temps de marche (minutes) depuis un point vers toutes les cellules de la grille."""
    if 'cout' not in d:
        d['cout'] = cout_tobler(d)
    l, c = lc(d, [x], [y])
    m = MCP_Geometric(d['cout'], sampling=(d['res'], d['res']))
    cum, _ = m.find_costs([(int(l[0]), int(c[0]))])
    return cum / 60


# ---------------------------------------------------------------- hasard
def points_aleatoires(d, n, masque=None, graine=0):
    """n points tirés uniformément dans la zone ; si `masque` (grille 30 m) est donné, seulement dans ses cellules."""
    rng = np.random.default_rng(graine)
    x0, y0, x1, y1 = d['zone'].total_bounds
    ok = d['in_zone'] if masque is None else (d['in_zone'] & masque)
    xs, ys = [], []
    while len(xs) < n:
        x = rng.uniform(x0, x1, 4 * n); y = rng.uniform(y0, y1, 4 * n)
        l, c = lc(d, x, y)
        k = ok[l, c]
        xs += list(x[k]); ys += list(y[k])
    return np.array(xs[:n]), np.array(ys[:n])


def masque_hauteurs(d):
    """Hauteurs = sommets, et replats AU-DESSUS de leur voisinage (TPI > 0). La règle de la P1 classe aussi en
    « replat » des fonds plats (TPI proche de 0, pente < 5°) : 75 % des replats tirés au hasard ont un TPI < 0 et
    63 % sont dans la rizière, alors que les 6 sites sur replat ont tous un TPI de +2,3 à +4,6 m."""
    return (d['position'] == 'sommet') | ((d['position'] == 'replat') & (d['tpi'] > 0))


def rang(valeur, serie):
    """Part (%) des points aléatoires dont la valeur est inférieure à `valeur` (égalités comptées pour moitié)."""
    s = np.asarray(serie, float); s = s[~np.isnan(s)]
    return 100 * ((s < valeur).mean() + 0.5 * (s == valeur).mean())


# ---------------------------------------------------------------- habillage des cartes
def habiller(ax, d, titre, sources=SOURCES, barre=1000):
    """Titre, barre d'échelle, flèche du nord, sources, coordonnées en km UTM 38S."""
    from matplotlib.patches import Rectangle
    x0, y0, x1, y1 = d['zone'].total_bounds
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal')
    ax.set_title(titre, fontsize=11)
    ax.set_xticks(np.arange(x0, x1 + 1, 1000)); ax.set_yticks(np.arange(y0, y1 + 1, 1000))
    ax.set_xticklabels([f'{v / 1000:.0f}' for v in ax.get_xticks()], fontsize=7)
    ax.set_yticklabels([f'{v / 1000:.0f}' for v in ax.get_yticks()], fontsize=7)
    ax.set_xlabel('X UTM 38S (km)', fontsize=8); ax.set_ylabel('Y UTM 38S (km)', fontsize=8)
    bx, by = x0 + 250, y0 + 250
    ax.add_patch(Rectangle((bx, by), barre / 2, 60, fc='k', ec='k', zorder=9))
    ax.add_patch(Rectangle((bx + barre / 2, by), barre / 2, 60, fc='w', ec='k', zorder=9))
    ax.text(bx, by + 120, '0', fontsize=7, ha='center', zorder=9); ax.text(bx + barre, by + 120, f'{barre / 1000:g} km', fontsize=7, ha='center', zorder=9)
    ax.annotate('', xy=(x1 - 300, y1 - 380), xytext=(x1 - 300, y1 - 800), arrowprops=dict(arrowstyle='-|>', color='k', lw=1.5), zorder=9)
    ax.text(x1 - 300, y1 - 330, 'N', ha='center', va='bottom', fontsize=10, fontweight='bold', zorder=9)
    ax.figure.text(0.01, 0.005, sources, fontsize=6, color='0.3')
