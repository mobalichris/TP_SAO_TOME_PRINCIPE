# Niche écologique d'*Anopheles* à São Tomé-et-Príncipe

Données d'entrée pour un modèle de niche (MaxEnt) : occurrences d'*Anopheles* et 19 variables bioclimatiques.

## Contenu

| Élément | Description |
|---|---|
| `donnees/occurrences/` | 33 occurrences géoréférencées (1997-2024), shapefile et CSV, WGS 84 |
| `telecharger_worldclim_stp.py` | Télécharge WorldClim 2.1 et crée les 19 GeoTIFF |
| `donnees/worldclim/` | BIO1 à BIO19, environ 1 km, moyenne 1970-2000. **Non publié ici**, à créer avec le script |

## Recréer les rasters

    pip install requests rasterio
    python telecharger_worldclim_stp.py

WorldClim n'autorise pas la redistribution de ses données sans accord préalable : le dossier `donnees/worldclim/` est donc ignoré par Git.

## Occurrences

32 *An. coluzzii* et 1 *An. coustani*, sur 23 positions distinctes. Les anciens « *An. gambiae* » sont classés *An. coluzzii* ; le nom d'origine est dans `ESP_SRC`.

- `XY_UNIQ` : 1 = une seule occurrence par position et par espèce
- `PRECISION` : qualité de la localisation (7 points approximatifs)
- `BASE`, `ID_SRC`, `REF` : source de chaque occurrence

Les coordonnées GBIF sont exclues : elles correspondent au centre du pays ou à l'île entière.

## Limites

- 22 positions d'*An. coluzzii*, soit 19 pixels de 1 km : effectif faible.
- Échantillonnage concentré dans les zones basses et habitées.
- Trois positions côtières tombent sur un pixel de mer, sans valeur climatique.

## Sources

- Malaria Atlas Project, *Dominant Vector Surveys* : https://data.malariaatlas.org (références d'origine dans `REF`)
- NCBI BioSample, PRJNA607000
- doi:10.3389/fcimb.2021.633905 ; doi:10.1080/23802359.2020.1823273 ; doi:10.1371/journal.pone.0062964 ; doi:10.1093/jme/tjag067 ; doi:10.6084/m9.figshare.35352440
- Fick S.E., Hijmans R.J. (2017), WorldClim 2, *Int. J. Climatol.* 37, 4302-4315, doi:10.1002/joc.5086
