"""Étape F : ajoute à data/sites_inventaire.gpkg (couche `sites`) les critères C (formes), D (spectre, usage) et E (type). Lancer depuis la racine,
après controle_oeil_sites.py et typologie.py. La couche `possibles` reste sans critères (hors statistiques)."""
import pandas as pd, geopandas as gpd
R = '01_remote_sensing/resultats/'
c = pd.read_csv(R + 'sites_criteres.csv').merge(pd.read_csv(R + 'typologie.csv')[['id', 'type_site']], on='id', validate='1:1')
COLS = ['diametre_retenu_m', 'methode_diametre', 'diametre_auto_m', 'n_anneaux_retenu', 'source_anneaux', 'largeur_fosse_m', 'n_entrees', 'entrees_azimuts',
        'circularite', 'surface_interieure_m2', 'x_centre', 'y_centre', 'ecart_relatif_dates', 'altitude_m', 'pente_deg', 'tpi_m', 'position', 'dist_riziere_m',
        'denivele_riziere_m', 'd_ndvi_seche', 'd_ndvi_humide', 'd_ndmi_seche', 'd_ndmi_humide', 'd_vh_seche', 'd_vh_humide', 'signature_fosse_ndvi_seche',
        'part_arbres', 'part_cultures', 'part_herbe', 'part_riziere', 'n_batiments_interieur', 'usage_actuel', 'usage_retenu', 'usage_source',
        'hypothese_usage_passe', 'type_site']
c = c[['id'] + COLS].rename(columns={'usage_actuel': 'usage_auto'})   # « type » est un attribut des GeoDataFrame : la colonne s'appelle type_site
f = 'data/sites_inventaire.gpkg'
s = gpd.read_file(f, layer='sites'); p = gpd.read_file(f, layer='possibles')
s = s[[k for k in s.columns if k not in c.columns or k == 'id']].merge(c, on='id', how='left', validate='1:1')
assert s.diametre_retenu_m.notna().all() and s.type_site.notna().all() and len(s) == 34
s['emboite'] = s.n_anneaux_retenu >= 2
s.to_file(f, layer='sites', driver='GPKG'); p.to_file(f, layer='possibles', driver='GPKG')
print(len(s), 'sites,', len(s.columns), 'colonnes :', ', '.join(s.columns))
