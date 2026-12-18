"""Planche de contrôle à l'œil des sites (étapes C et D) : pour chaque site, Esri 2025 (1 m) et la photo Wayback de la version 2017-03-15
(photo antérieure à mars 2017), côte à côte, centrées sur le centre mesuré à l'étape C, avec le cercle de 220 m de côté et une barre de 50 m.
Étiquette = identifiant seul (ni usage, ni nombre d'anneaux calculés). Usage : python planche_controle_sites.py <gpkg> <couche> <formes_csv> <prefixe>"""
import sys, math
sys.path.insert(0, __file__.rsplit('planche_controle_sites.py', 1)[0])
import numpy as np, pandas as pd, geopandas as gpd, rasterio, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
import formes_sites as F
f, couche, formes_csv, prefixe = sys.argv[1:5]
g = gpd.read_file(f, layer=couche).to_crs(32738).reset_index(drop=True)
fo = pd.read_csv(formes_csv).set_index('id')
xy = [(fo.x_centre.get(i, np.nan), fo.y_centre.get(i, np.nan)) for i in g.id]
xy = [(x if np.isfinite(x) else p.x, y if np.isfinite(y) else p.y) for (x, y), p in zip(xy, g.geometry)]
def recup(k):
    x, y = xy[k]
    with rasterio.open(F.ESRI) as r: a = r.read(window=from_bounds(x - 110, y - 110, x + 110, y + 110, r.transform), boundless=True)
    lon, lat = gpd.GeoSeries(gpd.points_from_xy([x], [y]), crs=32738).to_crs(4326).iloc[0].coords[0]
    return np.moveaxis(a, 0, -1), F.image_wayback(lon, lat, 220)
with ThreadPoolExecutor(6) as ex: imgs = list(ex.map(recup, range(len(g))))
PAR = 6                                                       # sites par planche (2 images chacun)
for p0 in range(0, len(g), PAR):
    sous = range(p0, min(p0 + PAR, len(g))); H = 4.3 * len(sous) + 0.9; fig, axes = plt.subplots(len(sous), 2, figsize=(10, H), squeeze=False)   # 0,9 pouce réservé au titre
    for ax2, k in zip(axes, sous):
        (a25, (old, mpp, d, sat)) = imgs[k]
        if not d and isinstance(fo.date_ancienne.get(g.id[k]), str) and fo.date_ancienne[g.id[k]][:2] == '20': d, sat = fo.date_ancienne[g.id[k]], fo.satellite_ancienne[g.id[k]]   # serveur de métadonnées parfois muet : date lue à l'étape C
        for ax, im, m, tit in ((ax2[0], a25, 1.0, 'Esri 2025-05-24 (WorldView-3)'), (ax2[1], np.asarray(old), mpp, f'Wayback 2017-03-15 : photo du {d} ({sat})' if d else 'Wayback version 2017-03-15 (date de la photo inconnue)')):
            ax.imshow(im); h = im.shape[0]; ax.plot(h / 2, h / 2, '+', color='yellow', ms=12, mew=1.5)
            ax.plot([8, 8 + 50 / m], [h - 10, h - 10], color='white', lw=4, solid_capstyle='butt'); ax.annotate('N', xy=(h - 14, 8), xytext=(h - 14, 34), color='white', ha='center', fontsize=12, fontweight='bold', arrowprops=dict(arrowstyle='-|>', color='white', lw=2)); ax.text(8, h - 16, '50 m', color='white', fontsize=11, fontweight='bold')
            ax.text(5, 5, g.id[k], fontsize=14, fontweight='bold', va='top', bbox=dict(fc='white', ec='k')); ax.set_title(tit, fontsize=10); ax.axis('off')
    fig.suptitle(f'Contrôle à l\'œil des sites (usage actuel, anneaux, évolution) – planche {p0 // PAR + 1}\nVignettes de 220 m, nord en haut. '
                 'Croix jaune = centre mesuré (étape C).\nSources : Esri World Imagery et World Imagery Wayback (Vantor/Maxar) ; date de chaque photo ancienne : métadonnées Esri.', fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.9 / H)); fig.savefig(f"01_remote_sensing/figures/{prefixe}_{p0 // PAR + 1:02d}.png", dpi=90); plt.close(fig)
print(len(g), 'sites,', (len(g) - 1) // PAR + 1, 'planches')
