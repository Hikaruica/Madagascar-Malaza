"""Remplit le graphe de connaissances (graphe_malaza.ttl) à partir de l'inventaire de la P1 et des résultats de la P2.

Lancer depuis le dossier 03_geographic_knowledge :  python construire_graphe.py
Entrées : ../data/sites_inventaire.gpkg (P1) ; ../02_geodata_processing/resultats/*.csv et donnees/reseau_vallees.gpkg (P2).
Rien n'est inventé : une valeur manquante dans l'inventaire (NaN) ne crée pas de triplet.
"""
from pathlib import Path
import math
import pandas as pd
import geopandas as gpd
from rdflib import Graph, Namespace, Literal, BNode, URIRef
from rdflib.namespace import RDF, RDFS, XSD, OWL

ICI = Path(__file__).resolve().parent
P2 = ICI.parent / '02_geodata_processing'
MLZ = Namespace('https://github.com/Hikaruica/Madagascar-Malaza/ontologie#')
GEO = Namespace('http://www.opengis.net/ont/geosparql#')
DCT = Namespace('http://purl.org/dc/terms/')
CRS = '<http://www.opengis.net/def/crs/EPSG/0/32738> '

g = Graph(); g.bind('mlz', MLZ); g.bind('geo', GEO); g.bind('dcterms', DCT); g.bind('owl', OWL)
ok = lambda v: v is not None and not (isinstance(v, float) and math.isnan(v)) and v != ''
def lit(v, t=XSD.decimal):
    return Literal(round(float(v), 2), datatype=t) if t == XSD.decimal else Literal(int(v), datatype=t) if t == XSD.integer else Literal(v)
def ajouter(sujet, prop, v, t=XSD.decimal):
    if ok(v): g.add((sujet, prop, lit(v, t)))
def wkt(sujet, geom):
    n = BNode(); g.add((sujet, GEO.hasGeometry, n)); g.add((n, RDF.type, GEO.Geometry))
    g.add((n, GEO.asWKT, Literal(CRS + geom.wkt, datatype=GEO.wktLiteral)))

# ------------------------------------------------------------------ sites (P1 + mesures de la P2)
sites = gpd.read_file(ICI.parent / 'data/sites_inventaire.gpkg', layer='sites')
mes = pd.read_csv(P2 / 'resultats/mesures_sites.csv').set_index('id')
grp = pd.read_csv(P2 / 'resultats/sites_groupes_visibilite.csv').set_index('id')
POS = {'sommet': MLZ.sommet, 'replat': MLZ.replat, 'versant': MLZ.versant, 'bas de pente ou fond': MLZ.basDePente}
USA = {'habite': MLZ.habite, 'cultive': MLZ.cultive, 'boise': MLZ.boise, 'herbe': MLZ.herbe, 'indetermine': MLZ.indetermine}
FORME = {'simple': MLZ.SiteSimple, 'emboîté': MLZ.SiteEmboite, 'accolé': MLZ.SiteAccole}
site = lambda i: MLZ['site_' + i]

for _, r in sites.iterrows():
    S = site(r.id); m = mes.loc[r.id]
    g.add((S, RDF.type, MLZ.SiteAFosses)); g.add((S, RDF.type, FORME[r.forme_anneaux]))
    g.add((S, RDFS.label, Literal(r.nom if ok(r.nom) else f'site {r.id}', lang='fr')))
    ajouter(S, MLZ.identifiant, r.id, None); ajouter(S, MLZ.groupeP1, r.type_site, None)
    g.add((S, MLZ.aPourPosition, POS[r.position])); g.add((S, MLZ.aPourUsage, USA[r.usage_retenu]))
    ajouter(S, MLZ.hypotheseUsagePasse, r.hypothese_usage_passe, None)
    g.add((S, MLZ.fiabilite, Literal('site confirmé par deux lecteurs à l\'aveugle (P1, ' + r.source + ')', lang='fr')))
    g.add((S, DCT.source, Literal('P1 : data/sites_inventaire.gpkg ; P2 : resultats/mesures_sites.csv')))
    wkt(S, r.geometry)
    # morphologique
    ajouter(S, MLZ.diametreExterieur_m, r.diametre_retenu_m); ajouter(S, MLZ.nombreAnneaux, r.n_anneaux_retenu, XSD.integer)
    ajouter(S, MLZ.circularite, r.circularite); ajouter(S, MLZ.altitude_m, r.altitude_m); ajouter(S, MLZ.tpi_m, r.tpi_m)
    ajouter(S, MLZ.distanceRiziere_m, r.dist_riziere_m); ajouter(S, MLZ.deniveleRiziere_m, r.denivele_riziere_m)
    ajouter(S, MLZ.distanceSourceProbable_m, m.dist_source_m); ajouter(S, MLZ.distanceTalweg_m, m.dist_talweg_m)
    ajouter(S, MLZ.rizVue2km_ha, m.riz_vue_2km_ha); ajouter(S, MLZ.rizAccessible15min_ha, m.riz_15min_ha)
    # biophysique
    ajouter(S, MLZ.deltaNDVIHumide, r.d_ndvi_humide); ajouter(S, MLZ.deltaNDVISeche, r.d_ndvi_seche)
    ajouter(S, MLZ.deltaVHSeche_dB, r.d_vh_seche); ajouter(S, MLZ.signatureFosseNDVISeche, r.signature_fosse_ndvi_seche)
    # enceintes : emboîtées (l'une dans l'autre), accolées (côte à côte) ou simple
    nb = 2 if r.forme_anneaux == 'accolé' else int(r.n_anneaux_retenu)
    E = [MLZ[f'enceinte_{r.id}_{k + 1}'] for k in range(nb)]
    for k, e in enumerate(E):
        g.add((e, RDF.type, MLZ.Enceinte)); g.add((S, MLZ.aPourEnceinte, e))
        f = MLZ[f'fosse_{r.id}_{k + 1}']; g.add((f, RDF.type, MLZ.Fosse)); g.add((f, MLZ.faitPartieDe, e))
        if r.forme_anneaux == 'emboîté' and k > 0:
            g.add((e, MLZ.emboiteeDans, E[k - 1]))           # enceinte k+1 à l'intérieur de l'enceinte k
    if r.forme_anneaux == 'accolé':
        g.add((E[0], MLZ.accoleeA, E[1]))
    ajouter(E[0], MLZ.diametreExterieur_m, r.diametre_retenu_m)   # seul le diamètre extérieur est mesuré : rien pour les autres
    ajouter(MLZ[f'fosse_{r.id}_1'], MLZ.largeurFosse_m, r.largeur_fosse_m)

# Malaza : informations de terrain rapportées par Gadal (BINOME.md) – non vérifiées par nous
M = site('B024')
g.add((M, MLZ.periodeOccupation, Literal('XIIIe-XIVe siècle – XIXe siècle', lang='fr')))
for k in range(1, 4):
    t = MLZ[f'coffre_B024_{k}']; g.add((t, RDF.type, MLZ.CoffreFuneraire)); g.add((t, MLZ.faitPartieDe, M))
    g.add((t, MLZ.fiabilite, Literal('terrain (Gadal), rapporté dans BINOME.md ; non vérifié par la P1 ni la P2', lang='fr')))

# ------------------------------------------------------------------ vallées, rizières, adjacence
tv = pd.read_csv(P2 / 'resultats/vallees.csv')
for _, r in tv.iterrows():
    V = MLZ[f'vallee_{r.vallee}']; Rz = MLZ[f'riziere_{r.vallee}']
    g.add((V, RDF.type, MLZ.ValleeRizicole if r.rizicole else MLZ.Vallee)); g.add((V, RDFS.label, Literal(f'vallée {r.vallee}', lang='fr')))
    ajouter(V, MLZ.surface_ha, r.surface_drainee_km2 * 100)
    T = MLZ[f'talweg_{r.vallee}']; g.add((T, RDF.type, MLZ.Talweg)); g.add((T, MLZ.faitPartieDe, V))
    if r.riziere_ha > 0:
        g.add((Rz, RDF.type, MLZ.Riziere)); g.add((V, MLZ.aPourRiziere, Rz)); ajouter(Rz, MLZ.surface_ha, r.riziere_ha)
for _, r in pd.read_csv(P2 / 'resultats/vallees_adjacentes.csv').iterrows():
    g.add((MLZ[f'vallee_{r.vallee_a}'], MLZ.estAdjacenteA, MLZ[f'vallee_{r.vallee_b}']))

# ------------------------------------------------------------------ relations site → vallée (domine, contrôle)
for _, r in pd.read_csv(P2 / 'resultats/relations_sites_vallees.csv').iterrows():
    g.add((site(r.site), MLZ.controle if r.controle else MLZ.domine, MLZ[f'vallee_{r.vallee}']))

# ------------------------------------------------------------------ territoires et unités S1-S4
tt = pd.read_csv(P2 / 'resultats/territoires.csv').set_index('id')
us = pd.read_csv(P2 / 'resultats/unites_S1_S4.csv').set_index('id')
CLS = {1: MLZ.UniteS1, 2: MLZ.UniteS2, 3: MLZ.UniteS3, 4: MLZ.UniteS4}
for i in sites.id:
    T = MLZ[f'territoire_{i}']; g.add((T, RDF.type, MLZ.Territoire)); g.add((site(i), MLZ.aPourTerritoire, T))
    ajouter(T, MLZ.surface_ha, tt.loc[i, 'surface_ha'])
    for u, c in CLS.items():
        U = MLZ[f'unite_S{u}_{i}']; g.add((U, RDF.type, c)); g.add((U, MLZ.faitPartieDe, T)); ajouter(U, MLZ.surface_ha, us.loc[i, f'S{u}_ha'])

# ------------------------------------------------------------------ sources probables
src = pd.read_csv(P2 / 'resultats/sources_probables_territoires.csv')
riz_ha = tv.set_index('vallee').riziere_ha
from shapely.geometry import Point
for _, r in src.iterrows():
    Sp = MLZ['source_' + r.id]; g.add((Sp, RDF.type, MLZ.SourceProbable)); ajouter(Sp, MLZ.altitude_m, r.altitude_m)
    g.add((Sp, MLZ.fiabilite, Literal('tête de vallon de 5 ha sur le MNT GLO-30 (hypothèse, non vérifiée)', lang='fr')))
    wkt(Sp, Point(r.x, r.y))
    if r.vallee_025 >= 0:
        g.add((Sp, MLZ.sEcouleVers, MLZ[f'vallee_{r.vallee_025}']))
        if riz_ha.get(r.vallee_025, 0) > 0:
            g.add((Sp, MLZ.alimente, MLZ[f'riziere_{r.vallee_025}']))
    if ok(r.site_territoire):
        g.add((Sp, MLZ.estDansTerritoireDe, site(r.site_territoire)))
        g.add((Sp, MLZ.estDansUnite, MLZ[f'unite_S{int(r.unite)}_{r.site_territoire}']))

# ------------------------------------------------------------------ relations entre sites
for _, r in pd.read_csv(P2 / 'resultats/intervisibilite_sites.csv').iterrows():
    g.add((site(r.site_i), MLZ.voit, site(r.site_j)))
xy = sites.set_index('id')[['x_centre', 'y_centre']]
for a in xy.index:
    for b in xy.index:
        if a < b and math.dist(xy.loc[a], xy.loc[b]) < 500:
            g.add((site(a), MLZ.estProcheDe, site(b)))

g.add((URIRef('https://github.com/Hikaruica/Madagascar-Malaza/graphe'), RDF.type, OWL.Ontology))
g.add((URIRef('https://github.com/Hikaruica/Madagascar-Malaza/graphe'), OWL.imports, URIRef('https://github.com/Hikaruica/Madagascar-Malaza/ontologie')))
g.serialize(ICI / 'graphe_malaza.ttl', format='turtle')
print(len(g), 'triplets écrits dans graphe_malaza.ttl')
