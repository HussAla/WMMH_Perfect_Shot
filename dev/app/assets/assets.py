# ce fichier permet de simplifier l'importation d'image

from pathlib import Path

ASSETS = Path("dev/app/assets")

def img(name):
    return str(ASSETS / name)
