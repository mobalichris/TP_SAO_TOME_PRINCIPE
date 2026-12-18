"""Télécharge les 19 variables bioclimatiques WorldClim 2.1 (30 s, ~1 km, moyenne 1970-2000)
de São Tomé-et-Príncipe et les sépare en 19 GeoTIFF.

Installation (une fois) : pip install requests rasterio
Si STP_wc2.1_30s_bio.tif est déjà dans donnees/worldclim, il n'est pas retéléchargé.
"""
from pathlib import Path
import numpy as np
import rasterio
import requests

URL = "https://geodata.ucdavis.edu/climate/worldclim/2_1/tiles/iso/STP_wc2.1_30s_bio.tif"
ICI = Path(__file__).resolve().parent
SORTIE = ICI / "donnees" / "worldclim"
SOURCE = SORTIE / "STP_wc2.1_30s_bio.tif"

NOMS = {
    1: "Température moyenne annuelle (°C)",
    2: "Amplitude diurne moyenne (°C)",
    3: "Isothermalité (BIO2/BIO7 x 100)",
    4: "Saisonnalité de la température (écart-type x 100)",
    5: "Température max du mois le plus chaud (°C)",
    6: "Température min du mois le plus froid (°C)",
    7: "Amplitude thermique annuelle (°C)",
    8: "Température moyenne du trimestre le plus humide (°C)",
    9: "Température moyenne du trimestre le plus sec (°C)",
    10: "Température moyenne du trimestre le plus chaud (°C)",
    11: "Température moyenne du trimestre le plus froid (°C)",
    12: "Précipitations annuelles (mm)",
    13: "Précipitations du mois le plus humide (mm)",
    14: "Précipitations du mois le plus sec (mm)",
    15: "Saisonnalité des précipitations (coefficient de variation)",
    16: "Précipitations du trimestre le plus humide (mm)",
    17: "Précipitations du trimestre le plus sec (mm)",
    18: "Précipitations du trimestre le plus chaud (mm)",
    19: "Précipitations du trimestre le plus froid (mm)",
}


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    if not SOURCE.exists():
        print("Téléchargement...")
        r = requests.get(URL, timeout=120)
        r.raise_for_status()
        SOURCE.write_bytes(r.content)

    fichiers = []
    with rasterio.open(SOURCE) as s:
        if s.count != 19:
            raise SystemExit(f"19 bandes attendues, {s.count} trouvées : fichier incorrect.")
        # Ordre des bandes : lu dans leurs noms (« ..._bio_12 ») quand ils existent
        numeros = []
        for i, d in enumerate(s.descriptions, 1):
            fin = (d or "").rsplit("_", 1)[-1]
            numeros.append(int(fin) if fin.isdigit() else i)
        if sorted(numeros) != list(range(1, 20)):
            raise SystemExit(f"Noms de bandes inattendus : {s.descriptions}")
        profil = s.profile.copy()
        profil.update(driver="GTiff", count=1, compress="deflate")
        for bande, n in sorted(enumerate(numeros, 1), key=lambda x: x[1]):
            a = s.read(bande, masked=True)
            f = SORTIE / f"STP_wc2.1_30s_bio_{n:02d}.tif"
            with rasterio.open(f, "w", **profil) as d:
                d.write(a.filled(s.nodata) if s.nodata is not None else a.data, 1)
                d.set_band_description(1, f"BIO{n} - {NOMS[n]}")
            fichiers.append(f)
            v = np.ma.masked_invalid(a).compressed()
            print(f"BIO{n:<2} {NOMS[n]:<58} min {v.min():9.2f}  max {v.max():9.2f}")

    print(f"\nTerminé : {len(fichiers)} fichiers dans {SORTIE}")


if __name__ == "__main__":
    main()
