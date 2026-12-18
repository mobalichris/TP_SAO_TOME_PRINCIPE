# Niche écologique d'*Anopheles* à São Tomé-et-Príncipe

Données d'entrée pour un modèle de niche (MaxEnt) : occurrences d'*Anopheles* et 19 variables bioclimatiques.

## Contenu

| Élément | Description |
|---|---|
| `donnees/occurrences/` | 33 occurrences géoréférencées (1997-2024), shapefile et CSV, WGS 84 |
| `bioclim/` | 19 couches bioclimatiques (BIO1 à BIO19), CHELSA V2.1, environ 1 km, moyenne 1981-2010, WGS 84 |

## Variables climatiques

CHELSA V2.1, licence CC0 (domaine public). Valeurs en unités réelles ; mer sans valeur (NaN).

BIO16 à BIO19 : cumul sur le trimestre (mm).

**Attention :** les écarts de température sont très faibles dans CHELSA sur ces îles : BIO2 = 1,2 à 1,5 °C (5,6 à 7,4 °C dans WorldClim 2.1) et BIO7 = 3,2 à 4,7 °C (8,7 à 9,8 °C dans WorldClim 2.1). Éviter BIO2, BIO3 et BIO7 dans un modèle.

| Fichier | Variable |
|---|---|
| `bio01_temperature_moyenne_annuelle.tif` | Température moyenne annuelle (°C) |
| `bio02_amplitude_diurne_moyenne.tif` | Amplitude diurne moyenne (°C) |
| `bio03_isothermalite.tif` | Isothermalité (BIO2/BIO7, de 0 à 1) |
| `bio04_saisonnalite_temperature.tif` | Saisonnalité de la température (écart-type x 100) |
| `bio05_temperature_max_mois_plus_chaud.tif` | Température max du mois le plus chaud (°C) |
| `bio06_temperature_min_mois_plus_froid.tif` | Température min du mois le plus froid (°C) |
| `bio07_amplitude_thermique_annuelle.tif` | Amplitude thermique annuelle (°C) |
| `bio08_temperature_trimestre_plus_humide.tif` | Température moyenne du trimestre le plus humide (°C) |
| `bio09_temperature_trimestre_plus_sec.tif` | Température moyenne du trimestre le plus sec (°C) |
| `bio10_temperature_trimestre_plus_chaud.tif` | Température moyenne du trimestre le plus chaud (°C) |
| `bio11_temperature_trimestre_plus_froid.tif` | Température moyenne du trimestre le plus froid (°C) |
| `bio12_precipitations_annuelles.tif` | Précipitations annuelles (mm) |
| `bio13_precipitations_mois_plus_humide.tif` | Précipitations du mois le plus humide (mm) |
| `bio14_precipitations_mois_plus_sec.tif` | Précipitations du mois le plus sec (mm) |
| `bio15_saisonnalite_precipitations.tif` | Saisonnalité des précipitations (coefficient de variation) |
| `bio16_precipitations_trimestre_plus_humide.tif` | Précipitations du trimestre le plus humide (mm) |
| `bio17_precipitations_trimestre_plus_sec.tif` | Précipitations du trimestre le plus sec (mm) |
| `bio18_precipitations_trimestre_plus_chaud.tif` | Précipitations du trimestre le plus chaud (mm) |
| `bio19_precipitations_trimestre_plus_froid.tif` | Précipitations du trimestre le plus froid (mm) |

## Occurrences

32 *An. coluzzii* et 1 *An. coustani*, sur 23 positions distinctes. Les anciens « *An. gambiae* » sont classés *An. coluzzii* ; le nom d'origine est dans `ESP_SRC`.

- `XY_UNIQ` : 1 = une seule occurrence par position et par espèce
- `PRECISION` : qualité de la localisation (7 points approximatifs)
- `BASE`, `ID_SRC`, `REF` : source de chaque occurrence

Les coordonnées GBIF sont exclues : elles correspondent au centre du pays ou à l'île entière.

## Limites

- 22 positions d'*An. coluzzii* : effectif faible.
- Échantillonnage concentré dans les zones basses et habitées.
- Climat moyen 1981-2010, captures de 1997 à 2024.

## Sources

- Malaria Atlas Project, *Dominant Vector Surveys* : https://data.malariaatlas.org (références d'origine dans `REF`)
- NCBI BioSample, PRJNA607000
- doi:10.3389/fcimb.2021.633905 ; doi:10.1080/23802359.2020.1823273 ; doi:10.1371/journal.pone.0062964 ; doi:10.1093/jme/tjag067 ; doi:10.6084/m9.figshare.35352440
- Karger D.N. et al. (2017), CHELSA, *Scientific Data* 4, 170122, doi:10.1038/sdata.2017.122 ; données V2.1 : doi:10.16904/envidat.228.v2.1
