"""Étape C – formes de chaque site (méthode des 36 rayons de Malaza, notebook 02, partie 4, généralisée).
Usage : python formes_sites.py <gpkg> <couche> <sortie_csv>   (lancé depuis la racine du dépôt)

Pour chaque site, sur deux images de dates différentes (Esri 2025 à 1 m, et une photo Wayback plus ancienne) :
0. centre de départ cherché à ± 20 m (anneau le plus complet) ;
1. 36 rayons depuis le centre (un tous les 10°), luminosité lue tous les 0,5 m de 8 à 95 m ;
2. sur chaque rayon, tous les creux sombres nets (contraste ≥ 8 niveaux de gris avec les deux bords, à 6-12 m) ;
3. un ANNEAU = un rayon (± 4 m) où au moins 40 % des 36 rayons ont un creux ; anneaux séparés d'au moins 10 m ;
4. l'anneau principal (le plus marqué) : creux le plus sombre à ± 8 m sur chaque rayon -> cercle des moindres carrés ;
   le centre est recalé deux fois sur ce cercle ; diamètre à l'axe du fossé ;
5. largeur du fossé = largeur du creux à mi-profondeur (médiane des rayons) ;
6. entrée = au moins 2 rayons voisins (≥ 20°) sans creux sur l'anneau principal ; orientation = azimut du milieu ;
6 bis. nombre d'anneaux = anneau principal + anneaux secondaires formant un arc continu ≥ 90° (9 rayons) au même rayon ± 4 m à chaque date
   disponible (un fossé partiel compte, un creux isolé non) ; sur la photo ancienne, on mesure l'anneau le plus proche
   de l'anneau principal de 2025 (sinon on comparerait deux anneaux différents) ;
7. répétabilité (contrat C) : |D 2025 − D ancienne| / D 2025 ≤ 0,20.
Relief (GLO-30, 30 m) : altitude, pente, TPI (altitude − moyenne de 150 à 500 m), dénivelé et distance à la rizière la plus proche
(carte RF optique validée, étape G). Règle de position : TPI > +5 m sommet ; TPI < −5 m bas de pente ou fond ; sinon replat si pente < 5°, versant sinon."""
import io, json, math, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from PIL import Image
from rasterio.windows import from_bounds
from scipy.ndimage import gaussian_filter, map_coordinates, uniform_filter1d, distance_transform_edt

ESRI = 'data/lourd/esri_world_imagery_2025-05-24_1m.tif'
MNT = 'data/rasters_p1/MNT_altitude_GLO30_systeme.tif'
RIZ = 'data/rasters_p1/riziere_rf_optique_systeme.tif'
RAYONS = np.arange(8, 95, 0.5)
AZ = np.arange(0, 360, 10)
WAYBACK_VERSION = '2017-03-15'          # version Wayback dont la photo est antérieure à 2025 à Malaza (2014, WV02, 0,5 m)
UA = {'User-Agent': 'Mozilla/5.0'}

def creux(prof, contraste_min=8):
    """Indices des creux sombres nets d'un profil, avec leur profondeur et leur largeur à mi-profondeur (m)."""
    out = []
    for i in range(1, len(prof) - 1):
        r = RAYONS[i]
        if not (prof[i] <= prof[i - 1] and prof[i] <= prof[i + 1]): continue
        g, d = (RAYONS > r - 12) & (RAYONS < r - 6), (RAYONS > r + 6) & (RAYONS < r + 12)
        if not g.any() or not d.any(): continue
        prof_ = min(np.median(prof[g]), np.median(prof[d])) - prof[i]
        if prof_ < contraste_min: continue
        s = prof[i] + prof_ / 2; a = b = i
        while a > 0 and prof[a] < s: a -= 1
        while b < len(prof) - 1 and prof[b] < s: b += 1
        out.append((i, prof_, RAYONS[b] - RAYONS[a]))
    return out

def profils(gris, cx, cy, mpp):
    return [map_coordinates(gris, [cy - RAYONS / mpp * np.cos(np.radians(a)), cx + RAYONS / mpp * np.sin(np.radians(a))], order=1) for a in AZ]

def anneaux(P):
    return anneaux_seuil(P, 0.40)

def anneaux_seuil(P, seuil):
    """Rayons (m) des anneaux : présents sur ≥ seuil des rayons à ± 4 m."""
    h = np.zeros(len(RAYONS))
    for p in P:
        m = np.zeros(len(RAYONS))
        for i, *_ in creux(p): m[max(i - 8, 0):i + 9] = 1          # ± 4 m
        h += m
    h = h / len(P); pics = []
    for i in np.argsort(-h):
        if h[i] < seuil: break
        if all(abs(RAYONS[i] - RAYONS[j]) >= 10 for j in pics): pics.append(i)
    return sorted((RAYONS[i], h[i]) for i in pics)

def arc_max(P, r):
    """Plus long arc continu (en rayons de 10°) où un creux est présent à r ± 4 m (le cercle est fermé)."""
    ok = [any(abs(RAYONS[i] - r) <= 4 for i, *_ in creux(p)) for p in P]
    if all(ok): return len(ok)
    best = run = 0
    for v in ok + ok:
        run = run + 1 if v else 0; best = max(best, run)
    return min(best, len(ok))

def mesurer(gris, mpp, cx, cy, R_cible=None, demi=20):
    """Anneaux et cercle principal autour de (cx, cy) en pixels ; recentrage 2 fois.
    R_cible (photo ancienne) : on mesure l'anneau le plus proche de celui de 2025 (même anneau), pas forcément le plus marqué."""
    # centre de départ : celui (± 20 m, pas de 4 m) où un anneau est le plus complet (photos anciennes décalées d'≈ 10 m, points des sites à ± 10-20 m)
    grille = [(cx + dx / mpp, cy + dy / mpp) for dx in range(-demi, demi + 1, 4) for dy in range(-demi, demi + 1, 4)]
    cx, cy = max(grille, key=lambda c: max([h for _, h in anneaux(profils(gris, c[0], c[1], mpp))], default=0))
    for _ in range(3):
        P = profils(gris, cx, cy, mpp); A = anneaux(P)
        if not A: return None
        R0 = max(A, key=lambda a: a[1])[0] if R_cible is None else min(A, key=lambda a: abs(a[0] - R_cible))[0]
        pts, larg, trous = [], [], []
        for a, p in zip(AZ, P):
            c = [k for k in creux(p) if abs(RAYONS[k[0]] - R0) <= 8]
            if not c: trous.append(a); continue
            i, _, w = min(c, key=lambda k: p[k[0]])
            pts.append((RAYONS[i] * math.sin(math.radians(a)), RAYONS[i] * math.cos(math.radians(a)))); larg.append(w)
        if len(pts) < 12: return None
        pts = np.array(pts)
        aa, bb, cc = np.linalg.lstsq(np.c_[pts, np.ones(len(pts))], -(pts ** 2).sum(1), rcond=None)[0]
        xc, yc = -aa / 2, -bb / 2; R = math.sqrt(max(xc ** 2 + yc ** 2 - cc, 1))
        cx, cy = cx + xc / mpp, cy - yc / mpp                        # recentrage sur le cercle ajusté
    ec = np.hypot(pts[:, 0] - xc, pts[:, 1] - yc) - R
    P = profils(gris, cx, cy, mpp)
    return dict(R=R, cx=cx, cy=cy, n_rayons=len(pts), ecart_type=float(ec.std()), largeur=float(np.median(larg)),
                anneaux=A, trous=trous, P=P, candidats=[r for r, h in anneaux_seuil(P, 0.25)])

def entrees(trous):
    """Groupes d'au moins 2 rayons voisins sans creux (le cercle est fermé : 350° touche 0°)."""
    s = set(trous); deb = [a for a in s if (a - 10) % 360 not in s]
    if len(s) == 36: return []
    out = []
    for d in deb:
        g = [d]
        while (g[-1] + 10) % 360 in s: g.append((g[-1] + 10) % 360)
        if len(g) >= 2: out.append(round((d + (len(g) - 1) * 5) % 360))
    return sorted(out)

def gris_esri(x, y, cote=230):
    with rasterio.open(ESRI) as r:
        a = r.read(window=from_bounds(x - cote / 2, y - cote / 2, x + cote / 2, y + cote / 2, r.transform), boundless=True)
    return gaussian_filter(a.astype(float).mean(0), 1), 1.0

# --- Wayback (photo ancienne), tuiles du zoom 17 comme dans le notebook 02 ---
def tel(url, essais=3, delai=60):
    for _ in range(essais):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=delai).read()
        except Exception: pass
    return b''
CONFIG = None
def version_wayback():
    global CONFIG
    if CONFIG is None:
        CONFIG = json.loads(tel('https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json'))
    return next(v for v in CONFIG.values() if WAYBACK_VERSION in v['itemTitle'])

def lonlat_px(lon, lat, z=17):
    n = 2 ** z * 256
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def gris_wayback(lon, lat, cote=230):
    img, mpp, d, sat = image_wayback(lon, lat, cote)
    return gaussian_filter(np.asarray(img, float).mean(2), 1), mpp, d, sat

def image_wayback(lon, lat, cote=230):
    v = version_wayback(); mpp = 156543.03392 * math.cos(math.radians(lat)) / 2 ** 17
    demi = int(cote / 2 / mpp); px, py = lonlat_px(lon, lat)
    tx0, ty0, tx1, ty1 = int((px - demi) // 256), int((py - demi) // 256), int((px + demi) // 256), int((py + demi) // 256)
    mos = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            t = tel(v['itemURL'].format(level=17, row=y, col=x))
            if t: mos.paste(Image.open(io.BytesIO(t)).convert('RGB'), ((x - tx0) * 256, (y - ty0) * 256))
    cx, cy = px - tx0 * 256, py - ty0 * 256
    img = mos.crop((int(cx - demi), int(cy - demi), int(cx + demi), int(cy + demi)))
    q = urllib.parse.urlencode({'geometry': f'{lon},{lat}', 'geometryType': 'esriGeometryPoint', 'inSR': 4326, 'spatialRel': 'esriSpatialRelIntersects',
                                'outFields': 'SRC_DATE,SRC_DESC', 'returnGeometry': 'false', 'f': 'json'})
    a = ((json.loads(tel(f"{v['metadataLayerUrl']}/6/query?{q}", 1, 15) or b'{}').get('features') or [{}])[0]).get('attributes', {})
    d = str(a.get('SRC_DATE') or '')
    return img, mpp, (f'{d[:4]}-{d[4:6]}-{d[6:]}' if len(d) == 8 else ''), a.get('SRC_DESC') or ''

def relief(g):
    with rasterio.open(MNT) as r: z = r.read(1); T = r.transform; res = r.res[0]
    with rasterio.open(RIZ) as r: riz = r.read(1); Tr = r.transform
    yy, xx = np.mgrid[-17:18, -17:18] * res; d = np.hypot(xx, yy); couronne = (d >= 150) & (d <= 500)
    gy, gx = np.gradient(z, res); pente = np.degrees(np.arctan(np.hypot(gx, gy)))
    dist, (iy, ix) = distance_transform_edt(riz != 1, return_indices=True)
    out = []
    for p in g.geometry:
        c, l = ~T * (p.x, p.y); c, l = int(c), int(l)
        w = z[max(l - 17, 0):l + 18, max(c - 17, 0):c + 18]; m = couronne[:w.shape[0], :w.shape[1]] if l >= 17 and c >= 17 else None
        tpi = float(z[l, c] - (w[m].mean() if m is not None and m.shape == w.shape else w.mean()))
        cr, lr = ~Tr * (p.x, p.y); cr, lr = int(cr), int(lr)
        xr, yr = Tr * (ix[lr, cr] + 0.5, iy[lr, cr] + 0.5); cz, lz = ~T * (xr, yr)
        pos = 'sommet' if tpi > 5 else 'bas de pente ou fond' if tpi < -5 else ('replat' if pente[l, c] < 5 else 'versant')
        out.append(dict(altitude_m=round(float(z[l, c]), 1), pente_deg=round(float(pente[l, c]), 1), tpi_m=round(tpi, 1), position=pos,
                        dist_riziere_m=round(float(dist[lr, cr]) * 10), denivele_riziere_m=round(float(z[l, c] - z[int(lz), int(cz)]), 1)))
    return pd.DataFrame(out, index=g.index)

def un_site(row):
    x, y = row.geometry.x, row.geometry.y
    gA, mA = gris_esri(x, y); c0 = gA.shape[0] / 2
    # anneaux D : position estimée (direction lue, distance supposée) -> recherche ± 40 m, sauf si le centre a été placé à l'œil
    demi = 8 if row.get('position_centre', 'candidat') == 'oeil' else 40 if row.id.startswith('D') else 20   # centre placé à l'œil : ± 8 m (précision du placement)
    A = mesurer(gA, mA, c0, c0, demi=demi)
    res = dict(id=row.id)
    if A:
        xA, yA = x + (A['cx'] - c0) * mA, y - (A['cy'] - c0) * mA
        if row.get('position_centre', 'candidat') == 'oeil': xA, yA = x, y   # centre placé à l'œil gardé : le recentrage peut suivre un autre anneau (D21)
        res.update(x_centre=round(xA, 1), y_centre=round(yA, 1), diametre_m=round(2 * A['R'], 1), n_anneaux=len(A['anneaux']),
                   rayons_anneaux_m=' ; '.join(f'{r:.0f}' for r, _ in A['anneaux']), diametre_ext_m=round(2 * A['anneaux'][-1][0], 1),
                   largeur_fosse_m=round(A['largeur'], 1), rayons_gardes=A['n_rayons'], ecart_cercle_m=round(A['ecart_type'], 1),
                   circularite=round(1 - A['ecart_type'] / A['R'], 3), surface_interieure_m2=round(math.pi * (A['R'] - A['largeur'] / 2) ** 2),
                   entrees_azimuts=' ; '.join(str(a) for a in entrees(A['trous'])), n_entrees=len(entrees(A['trous'])))
    lon, lat = gpd.GeoSeries([row.geometry], crs=32738).to_crs(4326).iloc[0].coords[0]
    gB, mB, dateB, satB = gris_wayback(lon, lat)
    B = mesurer(gB, mB, gB.shape[1] / 2, gB.shape[0] / 2, R_cible=A['R'] if A else None, demi=demi) if gB.std() > 1 else None
    M = A or B                                   # mesure 2025, sinon photo ancienne
    if M:
        # anneau principal + anneaux secondaires : arc continu ≥ 90° (9 rayons) au même rayon ± 4 m, à chacune des dates disponibles
        ann = [M['R']]
        for r in sorted(set(round(r) for r in (A['candidats'] if A else []) + (B['candidats'] if B else []))):
            if all(abs(r - q) >= 10 for q in ann) and all(arc_max(X['P'], r) >= 9 for X in (A, B) if X): ann.append(r)
        ann = sorted(ann)
        res.update(n_anneaux=len(ann), rayons_anneaux_m=' ; '.join(f'{r:.0f}' for r in ann), diametre_ext_m=round(2 * ann[-1], 1),
                   anneaux_deux_dates=bool(A and B))
    if B and not A:                              # pas de mesure 2025 : on garde celle de la photo ancienne (décalée d'≈ 10 m)
        res.update(x_centre=round(x + (B['cx'] - gB.shape[1] / 2) * mB, 1), y_centre=round(y - (B['cy'] - gB.shape[0] / 2) * mB, 1), diametre_ancien_seul=True, largeur_fosse_m=round(B['largeur'], 1), n_entrees=len(entrees(B['trous'])),
                   entrees_azimuts=' ; '.join(str(a) for a in entrees(B['trous'])), circularite=round(1 - B['ecart_type'] / B['R'], 3))
    res.update(date_ancienne=dateB or 'inconnue (serveur de métadonnées Esri injoignable le 18/12/2026)', satellite_ancienne=satB, diametre_ancien_m=round(2 * B['R'], 1) if B else np.nan)
    if A and B: res['ecart_relatif_dates'] = round(abs(2 * B['R'] - 2 * A['R']) / (2 * A['R']), 3)
    return res

if __name__ == '__main__':
    f, couche, sortie = sys.argv[1:4]
    g = gpd.read_file(f, layer=couche).to_crs(32738).reset_index(drop=True)
    with ThreadPoolExecutor(6) as ex: rows = list(ex.map(un_site, [r for _, r in g.iterrows()]))
    t = pd.DataFrame(rows)
    pts = gpd.GeoDataFrame(t, geometry=gpd.points_from_xy(t.x_centre.fillna(pd.Series(g.geometry.x)), t.y_centre.fillna(pd.Series(g.geometry.y))), crs=32738)
    t = pd.concat([t, relief(pts)], axis=1)
    t['repetable'] = t.ecart_relatif_dates <= 0.20
    # approche 2 (autre méthode, même image) : rayon de l'anneau Hough v1 le plus marqué à ± 10 m du centre (cache du notebook 06 :
    # score et rayon par pixel de 2 m sur l'image Esri 2025 ; rayons 18 à 90 m, pas de 4 m)
    S, Rh = np.load('data/lourd/cache_b/score_n.npy', mmap_mode='r'), np.load('data/lourd/cache_b/rayon_n.npy', mmap_mode='r')
    with rasterio.open(ESRI) as r: X0, Y1 = r.bounds.left, r.bounds.top
    dh = []
    for x, y in zip(t.x_centre.fillna(pd.Series(g.geometry.x)), t.y_centre.fillna(pd.Series(g.geometry.y))):
        l, c = int((Y1 - y) / 2), int((x - X0) / 2); w = np.asarray(S[l - 5:l + 6, c - 5:c + 6])
        i, j = np.unravel_index(np.argmax(w), w.shape); dh.append(2 * float(Rh[l - 5 + i, c - 5 + j]))
    t['diametre_hough_m'] = dh
    t['ecart_relatif_methodes'] = ((t.diametre_hough_m - t.diametre_m).abs() / t.diametre_m).round(3)
    t['repetable_methodes'] = t.ecart_relatif_methodes <= 0.20
    t['diametre_retenu_m'] = t.diametre_m.fillna(t.diametre_ancien_m).fillna(t.diametre_hough_m)
    t['methode_diametre'] = np.select([t.diametre_m.notna(), t.diametre_ancien_m.notna()], ['36 rayons (Esri 2025)', '36 rayons (photo ancienne)'], 'Hough v1')
    t.to_csv(sortie, index=False)
    print(t[['id', 'diametre_m', 'n_anneaux', 'rayons_anneaux_m', 'largeur_fosse_m', 'n_entrees', 'date_ancienne', 'diametre_ancien_m', 'ecart_relatif_dates', 'position']].to_string(index=False))
    ok = t.repetable.sum(); n = t.ecart_relatif_dates.notna().sum()
    print(f'approche 1, deux dates : répétables (≤ 20 %) {ok}/{len(t)} sites ; mesurables aux deux dates : {n} ; sans mesure 2025 : {t.diametre_m.isna().sum()}')
    print(f'approche 2, deux méthodes : {t.repetable_methodes.sum()}/{len(t)} sites', t[['id', 'diametre_m', 'diametre_hough_m', 'ecart_relatif_methodes']].to_string(index=False))
