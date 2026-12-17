# TP — Aléas climatiques, population et formations sanitaires
## São Tomé-et-Príncipe

Cours : *Assessment of climate-related health losses and damages*
Dav M. Ebengo — INOHA (Université de Kinshasa) & UMIE (INRB)
Mission IGAD / Ministère de la Santé STP, décembre 2026

Version Python (API Google Earth Engine) du TP initialement écrit pour le Code Editor.

### Contenu

| Élément | Description |
|---|---|
| `TP_STP_climate_hazards_health_facilities.py` | Script principal |
| `STP_health_facilities_template_2.csv` | Liste des formations sanitaires (name, latitude, longitude, type, district, dhis2_uid) |
| `donnees/` | Données sources : rasters GeoTIFF (UTM 32N, EPSG:32632) par île, pluies CHIRPS, districts et bande côtière en GeoJSON |
| `resultats/` | Tableau par district, exposition des formations sanitaires, graphique, carte HTML |

### Aléas analysés
- Zones inondables (HAND ≤ 5 m, pente < 10°)
- Glissements de terrain (pente > 30°, sans couvert forestier)
- Bande côtière (200 m)
- Inondation observée, décembre 2021 (Sentinel-1)
- Anomalie de pluie de l'événement (CHIRPS, normale 1991-2020)

Population : WorldPop 2020 (100 m). Relief : Copernicus GLO-30. Limites : geoBoundaries.

### Exécution
    pip install earthengine-api geemap folium pandas matplotlib requests
    python TP_STP_climate_hazards_health_facilities.py

Renseigner `EE_PROJECT` (projet Google Cloud enregistré pour Earth Engine) en haut du script.
