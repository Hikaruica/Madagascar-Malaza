"""Petites fonctions communes aux notebooks 01, 02 et 02b (P1) : Earth Engine, Sentinel-2, vignettes Esri et Wayback.
Importé par `from outils_p1 import *` depuis 01_remote_sensing/."""
import io, json, math, os, urllib.request
import ee
from PIL import Image

UA = {'User-Agent': 'Mozilla/5.0 (notebook)'}
ZOOM = 17                                                   # tuiles Esri : ≈ 1,1 m par pixel à Malaza
URL_ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{level}/{row}/{col}'


def connecter_ee():
    """Connexion à Earth Engine (projet du compte de Lou, ou variable EE_PROJECT)."""
    ee.Initialize(project=os.environ.get('EE_PROJECT', 'madagascar-516817'))


def lire_zone(fichier='../data/zone_malaza.geojson'):
    """Zone d'étude (1er objet du GeoJSON) et ses coordonnées brutes (le 2e objet est le centre de Malaza)."""
    with open(fichier, encoding='utf-8') as f:
        gj = json.load(f)
    return ee.Geometry.Polygon(gj['features'][0]['geometry']['coordinates']), gj


def masque_nuages(img):
    """Sentinel-2 L2A : enlève ombres (3), nuages (8, 9) et cirrus (10) de la bande SCL, passe en réflectance 0-1."""
    scl = img.select('SCL')
    propre = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10))
    return img.updateMask(propre).divide(10000).copyProperties(img, ['system:time_start'])


def collection_s2(zone, debut, fin):
    """Images Sentinel-2 L2A de la zone entre deux dates (fin exclue), moins de 60 % de nuages, nuages masqués."""
    return (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(zone).filterDate(debut, fin)
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60)).map(masque_nuages))


def indices(img):
    """Ajoute NDVI (végétation) et MNDWI (eau)."""
    return img.addBands([img.normalizedDifference(['B8', 'B4']).rename('NDVI'),
                         img.normalizedDifference(['B3', 'B11']).rename('MNDWI')])


def telecharger(url, essais=3):
    """Contenu d'une URL (3 essais) ; b'' si le serveur ne répond pas."""
    for _ in range(essais):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception:
            pass
    return b''


def lonlat_vers_pixel(lon, lat, z=ZOOM):
    """Position en pixels dans l'image du monde au zoom z (Web Mercator)."""
    n = 2 ** z * 256
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def vignette_tuiles(url_modele, lon, lat, cote_m):
    """Vignette carrée de cote_m mètres centrée sur (lon, lat), assemblée à partir de tuiles {level}/{row}/{col}.
    Renvoie l'image PIL et la taille d'un pixel en mètres."""
    m_par_pixel = 156543.03392 * math.cos(math.radians(lat)) / 2 ** ZOOM
    demi = int(cote_m / 2 / m_par_pixel)
    px, py = lonlat_vers_pixel(lon, lat)
    tx0, ty0, tx1, ty1 = int((px - demi) // 256), int((py - demi) // 256), int((px + demi) // 256), int((py + demi) // 256)
    mosaique = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            tuile = telecharger(url_modele.format(level=ZOOM, row=y, col=x))
            if tuile:
                mosaique.paste(Image.open(io.BytesIO(tuile)).convert('RGB'), ((x - tx0) * 256, (y - ty0) * 256))
            else:   # tuile absente (serveur muet ou pas d'image à cette date) : carré noir, signalé
                print(f'Attention : tuile {x}/{y} non reçue, carré noir dans la vignette ({lon:.5f}, {lat:.5f})')
    cx, cy = px - tx0 * 256, py - ty0 * 256
    return mosaique.crop((int(cx - demi), int(cy - demi), int(cx + demi), int(cy + demi))), m_par_pixel


if __name__ == '__main__':   # petit contrôle : Malaza tombe dans une tuile valide, la vignette a la bonne taille
    px, py = lonlat_vers_pixel(47.3523, -18.7681)
    assert 0 < px < 2 ** ZOOM * 256 and 0 < py < 2 ** ZOOM * 256
    img, mpp = vignette_tuiles(URL_ESRI, 47.3523, -18.7681, 100)
    assert abs(img.size[0] * mpp - 100) < 3, (img.size, mpp)
    print('outils_p1 : ok', img.size, round(mpp, 2))
