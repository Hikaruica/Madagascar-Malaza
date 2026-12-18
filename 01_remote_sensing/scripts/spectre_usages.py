"""Étape D – critères spectraux et usage actuel de chaque site.
Usage : python spectre_usages.py <gpkg> <couche> <formes_csv> <sortie_csv>   (depuis la racine du dépôt)

Zones de chaque site (rayon R et centre mesurés à l'étape C ; 30 m et le point du site si C n'a rien mesuré) :
- intérieur : disque de rayon max(R − largeur du fossé / 2, 15 m) ;
- fossé : anneau R − 5 m à R + 5 m ;
- témoin : anneau de même surface que l'intérieur, qui commence 20 m au-delà du fossé.
Indices (Earth Engine, mêmes images et même période que l'étape G : 2022-07-01 à 2025-07-01) : NDVI et NDMI Sentinel-2 (nuages
masqués par la SCL), VH Sentinel-1 (orbite 93, IW), médianes par saison : sèche = juillet-septembre, humide = janvier-mars.
Différences intérieur − témoin pour chaque indice et chaque saison ; signature du fossé = NDVI fossé − NDVI intérieur (saison sèche).
Occupation de l'intérieur : rizière = carte RF optique validée (étape G) ; bâti, arbres, cultures, herbe = Dynamic World 2025
(classe la plus fréquente de l'année). Règle d'usage actuel (écrite avant de l'appliquer) :
  habité si bâti ≥ 15 % ; sinon boisé si arbres ≥ 40 % ; sinon cultivé si rizière + cultures ≥ 40 % ; sinon abandonné en herbe.
Usage passé : hypothèse seulement, par règle sur la forme et la position (jamais présentée comme un fait)."""
import os, sys, math, ee, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.mask import mask
from shapely.geometry import Point
ee.Initialize(project=os.environ.get('EE_PROJECT', 'madagascar-516817'))
DEBUT, FIN, ORBITE = '2022-07-01', '2025-07-01', 93
RIZ = 'data/rasters_p1/riziere_rf_optique_systeme.tif'

def zones(x, y, R, w):
    ri = max(R - (w if np.isfinite(w) else 6) / 2, 15); p = Point(x, y)
    r1 = R + 20; r2 = math.sqrt(r1 ** 2 + ri ** 2)
    return dict(interieur=p.buffer(ri), fosse=p.buffer(R + 5).difference(p.buffer(max(R - 5, 1))), temoin=p.buffer(r2).difference(p.buffer(r1)))

def composites(region):
    def s2m(img):
        scl = img.select('SCL'); ok = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10))
        return img.updateMask(ok).normalizedDifference(['B8', 'B4']).rename('ndvi').addBands(img.updateMask(ok).normalizedDifference(['B8', 'B11']).rename('ndmi'))
    s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(region).filterDate(DEBUT, FIN).filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60)).map(s2m)
    s1 = (ee.ImageCollection('COPERNICUS/S1_GRD').filterBounds(region).filterDate(DEBUT, FIN).filter(ee.Filter.eq('instrumentMode', 'IW'))
          .filter(ee.Filter.eq('relativeOrbitNumber_start', ORBITE)).select('VH'))
    out = []
    for nom, (m1, m2) in {'seche': (7, 9), 'humide': (1, 3)}.items():
        f = ee.Filter.calendarRange(m1, m2, 'month')
        out.append(s2.filter(f).median().rename([f'ndvi_{nom}', f'ndmi_{nom}']))
        out.append(s1.filter(f).median().rename(f'vh_{nom}'))
    dw = ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1').filterBounds(region).filterDate('2025-01-01', '2026-01-01').select('label').mode()
    for k, c in {'bati': 6, 'arbres': 1, 'cultures': 4, 'herbe': 2}.items(): out.append(dw.eq(c).rename(f'dw_{k}'))
    return ee.Image.cat(out)

if __name__ == '__main__':
    f, couche, formes_csv, sortie = sys.argv[1:5]
    g = gpd.read_file(f, layer=couche).to_crs(32738).reset_index(drop=True)
    fo = pd.read_csv(formes_csv).set_index('id')
    feats, meta = [], []
    for _, s in g.iterrows():
        m = fo.loc[s.id] if s.id in fo.index else None
        ok = m is not None and pd.notna(m.diametre_m)
        x, y = (m.x_centre, m.y_centre) if ok else (s.geometry.x, s.geometry.y)
        R, w = (m.diametre_m / 2, m.largeur_fosse_m) if ok else (30.0, np.nan)
        meta.append(dict(id=s.id, rayon_utilise_m=round(R, 1), rayon_par_defaut=not ok))
        for z, geom in zones(x, y, R, w).items():
            gj = gpd.GeoSeries([geom], crs=32738).to_crs(4326).iloc[0].__geo_interface__
            feats.append(ee.Feature(ee.Geometry(gj), {'id': s.id, 'zone': z}))
    fc = ee.FeatureCollection(feats)
    img = composites(fc.geometry().bounds())
    red = img.reduceRegions(fc, ee.Reducer.mean().combine(ee.Reducer.count(), sharedInputs=True), scale=10, crs='EPSG:32738').getInfo()
    t = pd.DataFrame([dict(id=ft['properties']['id'], zone=ft['properties']['zone'], **{k: v for k, v in ft['properties'].items() if k not in ('id', 'zone')}) for ft in red['features']])
    w = t.pivot(index='id', columns='zone')
    res = pd.DataFrame(meta).set_index('id')
    for ind in ['ndvi', 'ndmi', 'vh']:
        for sa in ['seche', 'humide']:
            c = f'{ind}_{sa}_mean'
            res[f'{ind}_{sa}_interieur'] = w[(c, 'interieur')].round(3)
            res[f'd_{ind}_{sa}'] = (w[(c, 'interieur')] - w[(c, 'temoin')]).round(3)      # intérieur − témoin
    res['signature_fosse_ndvi_seche'] = (w[('ndvi_seche_mean', 'fosse')] - w[('ndvi_seche_mean', 'interieur')]).round(3)
    res['n_pixels_interieur'] = w[('ndvi_seche_count', 'interieur')]
    for k in ['bati', 'arbres', 'cultures', 'herbe']: res[f'part_{k}'] = w[(f'dw_{k}_mean', 'interieur')].round(2)
    # rizière : carte RF validée (étape G), part de pixels de l'intérieur
    with rasterio.open(RIZ) as r:
        part = []
        for _, s in g.iterrows():
            m = fo.loc[s.id] if s.id in fo.index else None; ok = m is not None and pd.notna(m.diametre_m)
            zi = zones(*((m.x_centre, m.y_centre, m.diametre_m / 2, m.largeur_fosse_m) if ok else (s.geometry.x, s.geometry.y, 30.0, np.nan)))['interieur']
            a, _ = mask(r, [zi], crop=True, nodata=255); a = a[a != 255]; part.append(round(float((a == 1).mean()), 2) if a.size else np.nan)
    res['part_riziere'] = part
    res['usage_actuel'] = np.select([res.part_bati >= 0.15, res.part_arbres >= 0.40, (res.part_riziere + res.part_cultures) >= 0.40],
                                    ['habité', 'boisé', 'cultivé'], 'abandonné en herbe')
    fo2 = fo.reindex(res.index)
    emboite, haut, bas = fo2.n_anneaux.fillna(0) >= 2, fo2.position.isin(['sommet', 'replat']), fo2.position.eq('bas de pente ou fond')
    res['hypothese_usage_passe'] = np.select([emboite & haut, ~emboite & bas, ~emboite & haut],
        ['hypothèse : site emboîté en hauteur, résidence seigneuriale ou royale possible (types de Gadal)',
         'hypothèse : site simple en bas de pente, site familial possible (types de Gadal)',
         'hypothèse : site simple en hauteur, site familial ou de contrôle possible'], 'indéterminé (forme ou position non mesurée)')
    res.reset_index().to_csv(sortie, index=False)
    print(res[['rayon_utilise_m', 'n_pixels_interieur', 'd_ndvi_humide', 'd_ndvi_seche', 'd_vh_humide', 'signature_fosse_ndvi_seche', 'part_bati', 'part_arbres', 'part_riziere', 'usage_actuel']].to_string())
    print(res.usage_actuel.value_counts().to_dict())
