# =====================================================================
# PRACTICAL — Climate hazards, population and health facilities
# São Tomé and Príncipe — PYTHON VERSION (Earth Engine Python API)
# Course: Assessment of climate-related health losses and damages
# Dav M. Ebengo — INOHA (Université de Kinshasa) & UMIE (INRB)
# IGAD / Ministry of Health STP mission, December 2026
#
# Same analysis as the Code Editor (JavaScript) script, section by section.
#
# Install once:   pip install earthengine-api geemap folium pandas matplotlib
# Runs as a plain script (PyCharm: right-click > Run). At the first run it
# creates ~/Documents/TP_STP_climat_sante/ with a "resultats" subfolder;
# the map opens in the browser.
# First run: ee.Authenticate() opens a browser to sign in with the Google
# account registered for Earth Engine (free non-commercial use).
# =====================================================================

import os
import ee
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------
# Project folder: created automatically at the first run in
#   ~/Documents/TP_STP_climat_sante/        (facility CSV goes here)
#   ~/Documents/TP_STP_climat_sante/resultats/  (tables, chart, map)
# ---------------------------------------------------------------------
HERE = os.path.join(os.path.expanduser('~'), 'Documents', 'TP_STP_climat_sante')
OUT = os.path.join(HERE, 'resultats')
os.makedirs(OUT, exist_ok=True)
print('0. Project folder:', HERE)

_CSV_NAME = 'STP_health_facilities_template_2.csv'
_csv_path = os.path.join(HERE, _CSV_NAME)
if not os.path.exists(_csv_path):
    # Use a copy placed next to the script if there is one, else an empty template
    _beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), _CSV_NAME)
    if os.path.exists(_beside) and os.path.abspath(_beside) != os.path.abspath(_csv_path):
        import shutil
        shutil.copy(_beside, _csv_path)
    else:
        with open(_csv_path, 'w', encoding='utf-8') as fh:
            fh.write('name,latitude,longitude,type,district,dhis2_uid\n')
    print('0. Facility list to fill in:', _csv_path)

# Google Cloud project registered for Earth Engine (required by recent
# versions of the API), e.g. 'ee-myname'
EE_PROJECT = 'ee-cmibolobolo3'

if not EE_PROJECT:
    raise SystemExit(
        "\nEE_PROJECT est vide. Indiquez en haut du script l'ID de votre projet "
        "Google Cloud enregistré pour Earth Engine (ex. 'ee-monnom').\n"
        "Pour en créer un : https://code.earthengine.google.com/register "
        "(usage non commercial).")

# True = forget the saved Google sign-in and choose the account again
# (use it if Python signed in with the wrong Google account)
FORCE_LOGIN = False


def _connect_ee():
    try:
        ee.Initialize(project=EE_PROJECT)
        return None
    except Exception as err:
        return str(err)


if FORCE_LOGIN:
    ee.Authenticate(force=True)
err = _connect_ee()

if err and ('required permission' in err or 'USER_PROJECT_DENIED' in err):
    # Signed in with an account that has no rights on this project:
    # sign in again, choosing the account that owns the project
    print(f"\nLe compte Google connecté n'a pas accès au projet '{EE_PROJECT}'.\n"
          "Une page de connexion va s'ouvrir : choisissez le compte qui possède "
          "ce projet (celui du Code Editor).\n")
    ee.Authenticate(force=True)
    err = _connect_ee()
elif err and not ('not registered' in err or 'Not signed up' in err):
    # Not signed in yet, or expired credentials
    ee.Authenticate()
    err = _connect_ee()

if err:
    raise SystemExit(
        f"\nConnexion à Earth Engine impossible avec le projet '{EE_PROJECT}'.\n"
        "Vérifiez que :\n"
        "  1. vous vous connectez avec le compte Google qui possède le projet ;\n"
        "  2. le projet est enregistré : https://code.earthengine.google.com/register ;\n"
        "  3. ce compte a le rôle « Service Usage Consumer » (ou Propriétaire) : "
        f"https://console.cloud.google.com/iam-admin/iam?project={EE_PROJECT}\n"
        f"Détail : {err}")
print('0. Earth Engine connected, project:', EE_PROJECT)


# ---------------------------------------------------------------------
# 0. PARAMETERS — groups may change these and compare results
# ---------------------------------------------------------------------
P = {
    'handMax': 5,             # m above nearest drainage: flood-prone below this
    'slopeLandslide': 30,     # degrees: landslide-susceptible above this
    'coastBuffer': 200,       # m: coastal strip width
    # Floods of late December 2021 (Sentinel-1 radar, works through clouds)
    'preStart': '2021-11-01', 'preEnd': '2021-12-20',
    'postStart': '2021-12-27', 'postEnd': '2022-01-20',
    'floodDbDrop': -3,        # dB: drop in VV backscatter that flags new water
    # Rainfall anomaly window (CHIRPS)
    'rainStart': '2021-12-15', 'rainEnd': '2022-01-05',
    'facilityBuffer': 100,    # m: a facility is exposed if a hazard is this close
}

# Health facilities — three options, they can be combined.
# Option A (simplest in Python): a local CSV with at least the columns
# name, latitude, longitude (the course template also has type, district,
# dhis2_uid). Leave '' to skip.
FACILITIES_CSV = _csv_path

# Option B: a CSV already uploaded as an Earth Engine asset.
FACILITIES_ASSET = ''  # e.g. 'projects/my-project/assets/stp_facilities'

# Option C: type a few facilities by hand, [name, latitude, longitude].
# Take coordinates from DHIS2 or from a GPS; do not guess them.
FACILITIES_MANUAL = [
    # ['Facility name', 0.0000, 6.0000],
]

RUN_EXPORTS = False  # True = start the Google Drive exports of section 9
DOWNLOAD_DATA = True  # True = save the source data to <project folder>/donnees (section 10)


def fc_to_df(fc):
    """Bring a (small) FeatureCollection back to the computer as a table."""
    feats = fc.getInfo()['features']
    return pd.DataFrame([f['properties'] for f in feats])


# ---------------------------------------------------------------------
# 1. BOUNDARIES (geoBoundaries; districts if available)
# ---------------------------------------------------------------------
adm2 = (ee.FeatureCollection('WM/geoLab/geoBoundaries/600/ADM2')
        .filter(ee.Filter.eq('shapeGroup', 'STP')))
adm1 = (ee.FeatureCollection('WM/geoLab/geoBoundaries/600/ADM1')
        .filter(ee.Filter.eq('shapeGroup', 'STP')))
adm = ee.FeatureCollection(ee.Algorithms.If(adm2.size().gt(0), adm2, adm1))
aoi = adm.geometry()
print('1. Administrative units:', adm.size().getInfo(),
      adm.aggregate_array('shapeName').getInfo())


# ---------------------------------------------------------------------
# 2. TERRAIN: elevation, slope, height above nearest drainage (HAND)
# ---------------------------------------------------------------------
demCol = ee.ImageCollection('COPERNICUS/DEM/GLO30').filterBounds(aoi).select('DEM')
dem = demCol.mosaic().setDefaultProjection(demCol.first().projection()).clip(aoi)
slope = ee.Terrain.slope(dem)
hand = ee.Image('MERIT/Hydro/v1_0_1').select('hnd').clip(aoi)

# Permanent water (to exclude from "new" flooding)
permWater = (ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence')
             .gt(80).unmask(0))

# Land cover (ESA WorldCover 10 m): 10 tree, 20 shrub, 30 grass, 40 crop,
# 50 built-up, 60 bare, 80 water, 90 wetland, 95 mangrove
lc = ee.ImageCollection('ESA/WorldCover/v200').first().select('Map').clip(aoi)
openCover = lc.eq(30).Or(lc.eq(40)).Or(lc.eq(50)).Or(lc.eq(60))


# ---------------------------------------------------------------------
# 3. HAZARD LAYERS
# ---------------------------------------------------------------------
# 3a. Flood-prone areas: low height above drainage, gentle slope
floodProne = (hand.lte(P['handMax']).And(slope.lt(10)).And(permWater.Not())
              .selfMask().rename('flood_prone'))

# 3b. Landslide-susceptible areas: steep and without tree cover
landslide = (slope.gt(P['slopeLandslide']).And(openCover)
             .selfMask().rename('landslide'))

# 3c. Coastal strip: land within P['coastBuffer'] m of the sea
inner = aoi.buffer(-P['coastBuffer'], 10)
coastStrip = aoi.difference(inner, 10)

# 3d. Observed flooding, late December 2021 (Sentinel-1 change detection)
s1 = (ee.ImageCollection('COPERNICUS/S1_GRD')
      .filterBounds(aoi)
      .filter(ee.Filter.eq('instrumentMode', 'IW'))
      .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV'))
      .select('VV'))
pre = s1.filterDate(P['preStart'], P['preEnd'])
post = s1.filterDate(P['postStart'], P['postEnd'])
print('3d. Sentinel-1 images before / after the event:',
      pre.size().getInfo(), post.size().getInfo(),
      '(if one is 0, widen the dates in section 0)')

floodObs = ee.Image(ee.Algorithms.If(
    pre.size().gt(0).And(post.size().gt(0)),
    post.median().focalMedian(50, 'circle', 'meters')
        .subtract(pre.median().focalMedian(50, 'circle', 'meters'))
        .lt(P['floodDbDrop'])
        .And(post.median().lt(-15))
        .And(hand.lt(15)).And(slope.lt(5)).And(permWater.Not()),
    ee.Image(0)
)).clip(aoi).selfMask().rename('flooded_2021')


# ---------------------------------------------------------------------
# 4. POPULATION (WorldPop 2020, ~100 m)
# ---------------------------------------------------------------------
pop = (ee.ImageCollection('WorldPop/GP/100m/pop')
       .filter(ee.Filter.eq('country', 'STP'))
       .filter(ee.Filter.eq('year', 2020))
       .first().select('population').clip(aoi))


# ---------------------------------------------------------------------
# 5. RAINFALL ANOMALY (CHIRPS daily, ~5 km)
# ---------------------------------------------------------------------
chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').select('precipitation')
rainEvent = chirps.filterDate(P['rainStart'], P['rainEnd']).sum()
d0, d1 = ee.Date(P['rainStart']), ee.Date(P['rainEnd'])
nDays = d1.difference(d0, 'day')


def _clim_year(y):
    start = ee.Date.fromYMD(y, d0.get('month'), d0.get('day'))
    return chirps.filterDate(start, start.advance(nDays, 'day')).sum()


clim = ee.ImageCollection.fromImages(ee.List.sequence(1991, 2020).map(_clim_year)).mean()
rainRatio = rainEvent.divide(clim.max(1)).rename('rain_ratio')


# ---------------------------------------------------------------------
# 6. HEALTH FACILITIES: exposure to each hazard
# ---------------------------------------------------------------------
def _point(name, lat, lon, **props):
    props = {k: v for k, v in props.items() if v is not None}
    return ee.Feature(ee.Geometry.Point([float(lon), float(lat)]), {'name': str(name), **props})


fac_list = []

# Option A: local CSV
if FACILITIES_CSV:
    try:
        df_fac = pd.read_csv(FACILITIES_CSV)
    except FileNotFoundError:
        df_fac = pd.DataFrame()
        print('6. CSV not found:', FACILITIES_CSV)
    if len(df_fac):
        missing = df_fac['latitude'].isna() | df_fac['longitude'].isna()
        if missing.any():
            print('6. Skipped (no coordinates):', df_fac.loc[missing, 'name'].tolist())
        df_fac = df_fac[~missing]
        # Rough São Tomé and Príncipe box: catches swapped lat/lon or typos
        outside = ~(df_fac['latitude'].between(-0.2, 1.9) & df_fac['longitude'].between(6.2, 7.7))
        if outside.any():
            print('6. WARNING, coordinates outside STP (lat/lon swapped?):',
                  df_fac.loc[outside, 'name'].tolist())
        for _, r in df_fac.iterrows():
            extra = {}
            for col, key in [('type', 'type'), ('dhis2_uid', 'dhis2_uid'),
                             ('district', 'district_dhis2')]:
                if col in df_fac.columns and pd.notna(r[col]):
                    extra[key] = str(r[col])
            fac_list.append(_point(r['name'], r['latitude'], r['longitude'], **extra))

# Option C: manual list
fac_list += [_point(n, lat, lon) for n, lat, lon in FACILITIES_MANUAL]

facilities = ee.FeatureCollection(fac_list)

# Option B: Earth Engine asset
if FACILITIES_ASSET:
    # At upload, set "X column" = longitude and "Y column" = latitude.
    assetFc = ee.FeatureCollection(FACILITIES_ASSET).map(
        lambda f: ee.Feature(f.geometry(), {'name': f.get('name')}))
    facilities = assetFc.merge(facilities)

n_fac = facilities.size().getInfo()
print('6. Health facilities loaded:', n_fac)

hazards = ee.Image.cat([floodProne.unmask(0), floodObs.unmask(0), landslide.unmask(0)])


def _facility_attrs(f):
    g = f.geometry().centroid(1)
    coastal = ee.Number(ee.Algorithms.If(g.intersects(coastStrip, 10), 1, 0))
    district = adm.filterBounds(g).aggregate_array('shapeName').join(';')
    elev = dem.reduceRegion(ee.Reducer.first(), g, 30).get('DEM')
    anyHaz = (ee.Number(f.get('flood_prone')).max(f.get('flooded_2021'))
              .max(f.get('landslide')).max(coastal))
    return ee.Feature(g, f.toDictionary()).set({
        'coastal': coastal, 'district': district,
        'elevation_m': elev, 'any_hazard': anyHaz})


facExposed = hazards.reduceRegions(
    collection=facilities.map(lambda f: f.buffer(P['facilityBuffer'])),
    reducer=ee.Reducer.max(),
    scale=30,
).map(_facility_attrs)

if n_fac > 0:
    df_facilities = fc_to_df(facExposed)
    print(f"6. Facility exposure (1 = hazard within {P['facilityBuffer']} m):")
    print(df_facilities.to_string(index=False))
    df_facilities.to_csv(os.path.join(OUT, 'STP_facility_exposure.csv'), index=False)
    # If 'district' (from the map) differs from 'district_dhis2' (from the
    # Ministry list), the facility's coordinates are probably wrong.


# ---------------------------------------------------------------------
# 7. DISTRICT TABLE: population and facilities exposed
# ---------------------------------------------------------------------
popStack = ee.Image.cat([
    pop.rename('pop_total'),
    pop.updateMask(floodProne).rename('pop_flood_prone'),
    pop.updateMask(floodObs).rename('pop_flooded_2021'),
    pop.updateMask(landslide).rename('pop_landslide'),
    pop.clip(coastStrip).rename('pop_coastal'),
]).unmask(0).clip(aoi)

districts = popStack.reduceRegions(collection=adm, reducer=ee.Reducer.sum(), scale=100)


def _district_facilities(d):
    fac = facExposed.filterBounds(d.geometry())
    return d.set({
        'n_facilities': fac.size(),
        'n_facilities_exposed': fac.filter(ee.Filter.eq('any_hazard', 1)).size()})


COLS = ['shapeName', 'pop_total', 'pop_flood_prone', 'pop_flooded_2021',
        'pop_landslide', 'pop_coastal', 'rain_ratio',
        'n_facilities', 'n_facilities_exposed']

districts = (rainRatio.reduceRegions(
                collection=districts,
                reducer=ee.Reducer.mean().setOutputs(['rain_ratio']),
                scale=1000)
             .map(_district_facilities)
             .select(COLS))

df_districts = fc_to_df(districts)[COLS]
print('7. District table:')
print(df_districts.round(2).to_string(index=False))
df_districts.to_csv(os.path.join(OUT, 'STP_district_exposure.csv'), index=False)

ax = df_districts.plot.bar(
    x='shapeName',
    y=['pop_flood_prone', 'pop_flooded_2021', 'pop_landslide', 'pop_coastal'],
    figsize=(10, 5))
ax.set_title('Population exposed to climate hazards, by district')
ax.set_ylabel('people (WorldPop 2020)')
ax.set_xlabel('')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(os.path.join(OUT, 'STP_population_exposed.png'), dpi=150)
plt.close()  # chart saved to file; no window, so the script does not pause


# ---------------------------------------------------------------------
# 8. MAP — saved as an HTML page and opened in the web browser
#    (works from PyCharm; no notebook needed)
# ---------------------------------------------------------------------
try:
    import geemap.foliumap as geemap

    m = geemap.Map()
    m.add_basemap('HYBRID')
    m.centerObject(adm, 9)
    m.addLayer(dem, {'min': 0, 'max': 1500, 'palette': ['#f7f4ea', '#8c6d46', '#3d2b1f']},
               'Elevation (m)', False)
    m.addLayer(slope, {'min': 0, 'max': 45, 'palette': ['white', 'black']}, 'Slope (deg)', False)
    m.addLayer(rainRatio, {'min': 0.5, 'max': 3, 'palette': ['#d7191c', '#ffffbf', '#2c7bb6']},
               'Rain event / normal (CHIRPS)', False)
    m.addLayer(pop, {'min': 0, 'max': 50, 'palette': ['#ffffcc', '#fd8d3c', '#800026']},
               'Population 2020', False)
    m.addLayer(ee.Image().paint(ee.FeatureCollection([ee.Feature(coastStrip)]), 1),
               {'palette': ['#2b8cbe']}, 'Coastal strip')
    m.addLayer(landslide, {'palette': ['#a6611a']}, 'Landslide-susceptible')
    m.addLayer(floodProne, {'palette': ['#74a9cf']}, 'Flood-prone (HAND)')
    m.addLayer(floodObs, {'palette': ['#08306b']}, 'Flooded, Dec 2021 (Sentinel-1)')
    m.addLayer(ee.Image().paint(adm, 0, 2), {'palette': ['white']}, 'Districts')
    if n_fac > 0:
        m.addLayer(facExposed.filter(ee.Filter.eq('any_hazard', 0)), {'color': '#1a9850'},
                   'Facilities: not exposed')
        m.addLayer(facExposed.filter(ee.Filter.eq('any_hazard', 1)), {'color': '#d73027'},
                   'Facilities: exposed')
    map_path = os.path.join(OUT, 'STP_carte_aleas.html')
    m.to_html(map_path)
    print('8. Map saved:', map_path)
    import webbrowser
    webbrowser.open('file://' + map_path)
except ImportError:
    print('8. Map skipped: install geemap and folium to get it.')


# ---------------------------------------------------------------------
# 9. EXPORTS to Google Drive (start directly from Python; follow them in
#    the Tasks tab of the Code Editor or with task.status())
# ---------------------------------------------------------------------
if RUN_EXPORTS:
    tasks = [
        ee.batch.Export.table.toDrive(collection=districts,
                                      description='STP_district_exposure', fileFormat='CSV'),
        ee.batch.Export.table.toDrive(collection=facExposed,
                                      description='STP_facility_exposure', fileFormat='CSV'),
        ee.batch.Export.image.toDrive(
            image=ee.Image.cat([floodProne.unmask(0), floodObs.unmask(0),
                                landslide.unmask(0)]).toByte(),
            description='STP_hazard_layers', region=aoi.bounds(), scale=30, maxPixels=1e10),
    ]
    for t in tasks:
        t.start()
        print('9. Export started:', t.status()['description'])


# ---------------------------------------------------------------------
# 10. DOWNLOAD THE DATA to <project folder>/donnees
#     Rasters: GeoTIFF, UTM zone 32N (EPSG:32632), one file per island
#     (São Tomé, Príncipe) so each request stays under Earth Engine's
#     direct-download size limit. Rainfall (CHIRPS, ~5 km): one file.
#     Vectors: GeoJSON (open in QGIS, ArcGIS, geopandas).
# ---------------------------------------------------------------------
if DOWNLOAD_DATA:
    import json
    import requests

    DATA = os.path.join(HERE, 'donnees')
    os.makedirs(DATA, exist_ok=True)
    CRS = 'EPSG:32632'

    islands = {
        'Principe': adm.filter(ee.Filter.eq('shapeName', 'Pagué')).geometry(),
        'SaoTome': adm.filter(ee.Filter.neq('shapeName', 'Pagué')).geometry(),
    }

    # name: (image, scale in m)
    rasters = {
        'altitude_m':                  (dem.toFloat(), 30),
        'pente_deg':                   (slope.toFloat(), 30),
        'hand_m':                      (hand.toFloat(), 90),
        'occupation_sol_worldcover':   (lc.toUint8(), 10),
        'eau_permanente':              (permWater.clip(aoi).toUint8(), 30),
        'population_worldpop_2020':    (pop.toFloat(), 100),
        'sentinel1_VV_avant_dB':       (pre.median().clip(aoi).toFloat(), 30),
        'sentinel1_VV_apres_dB':       (post.median().clip(aoi).toFloat(), 30),
        # 3 bands: flood_prone, flooded_2021, landslide (1 = hazard)
        'aleas_inond_inondobs_gliss':  (hazards.clip(aoi).toUint8(), 30),
    }
    rain = {
        'pluie_evenement_mm':          rainEvent.clip(aoi).toFloat(),
        'pluie_normale_1991_2020_mm':  clim.clip(aoi).toFloat(),
        'pluie_ratio_evenement_normale': rainRatio.clip(aoi).toFloat(),
    }

    def _download(img, name, scale, region):
        path = os.path.join(DATA, name + '.tif')
        if os.path.exists(path):
            print('10. Already there, skipped:', name + '.tif')
            return
        try:
            url = img.getDownloadURL({
                'name': name, 'scale': scale, 'crs': CRS,
                'region': region.bounds(), 'format': 'GEO_TIFF'})
            r = requests.get(url, timeout=900)
            r.raise_for_status()
            with open(path, 'wb') as fh:
                fh.write(r.content)
            print(f'10. Saved {name}.tif ({len(r.content) / 1e6:.1f} MB)')
        except Exception as e:
            print(f'10. FAILED {name}: {e}')

    for name, (img, scale) in rasters.items():
        for isl, geom in islands.items():
            _download(img, f'{name}_{isl}', scale, geom)

    for name, img in rain.items():
        _download(img, name, 5566, aoi)

    # Vectors
    def _save_geojson(fc, name):
        path = os.path.join(DATA, name + '.geojson')
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(fc.getInfo(), fh, ensure_ascii=False)
        print('10. Saved', name + '.geojson')

    _save_geojson(districts, 'districts_exposition')
    _save_geojson(ee.FeatureCollection([ee.Feature(coastStrip, {'largeur_m': P['coastBuffer']})]),
                  'bande_cotiere')
    if n_fac > 0:
        _save_geojson(facExposed, 'formations_sanitaires_exposition')

    print('10. Data folder:', DATA)
