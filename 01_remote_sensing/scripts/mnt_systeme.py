"""MNT Copernicus GLO-30 sur la zone 6 x 6 km (+ 600 m de marge pour le TPI), en UTM 38S à 30 m. Source : COPERNICUS/DEM/GLO30_2024_1 (Earth Engine)."""
import os, ee, numpy as np, geopandas as gpd, rasterio
from rasterio.transform import from_origin
ee.Initialize(project=os.environ.get('EE_PROJECT', 'madagascar-516817'))
x0, y0, x1, y1 = gpd.read_file('data/zone_systeme.geojson').to_crs(32738).total_bounds + np.array([-600, -600, 600, 600])
x0, y1 = np.floor(x0 / 30) * 30, np.ceil(y1 / 30) * 30; w, h = int(np.ceil((x1 - x0) / 30)), int(np.ceil((y1 - y0) / 30))
dem = ee.ImageCollection('COPERNICUS/DEM/GLO30_2024_1').select('DEM').mosaic()
grid = {'dimensions': {'width': w, 'height': h}, 'affineTransform': {'scaleX': 30, 'shearX': 0, 'translateX': float(x0), 'shearY': 0, 'scaleY': -30, 'translateY': float(y1)}, 'crsCode': 'EPSG:32738'}
z = ee.data.computePixels({'expression': dem, 'fileFormat': 'NUMPY_NDARRAY', 'grid': grid})['DEM'].astype(np.float32)
assert np.isfinite(z).all() and 1000 < z.mean() < 2000, z.mean()
with rasterio.open('data/rasters_p1/MNT_altitude_GLO30_systeme.tif', 'w', driver='GTiff', width=w, height=h, count=1, dtype='float32', crs='EPSG:32738',
                   transform=from_origin(x0, y1, 30, 30), compress='deflate') as r: r.write(z, 1)
print(z.shape, round(float(z.min())), round(float(z.max())))
