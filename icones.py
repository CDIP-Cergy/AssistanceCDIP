#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 CDIP
"""
Assistance CDIP : remplace les icônes de RustDesk par le logo CDIP.

Usage, depuis un clone des sources de RustDesk (après appliquer.py) :

    python3 icones.py [dossier-des-sources] [logo.png] [--play dossier-de-sortie]

  dossier-des-sources  racine du clone de RustDesk (défaut : .)
  logo.png             logo à utiliser, PNG transparent (défaut : icone/logo-cdip.png à côté de ce script)
  --play <dossier>     écrit aussi les visuels de la fiche Google Play (icône 512 x 512, graphique 1024 x 500)

Le fond de l'icône adaptative d'Android est blanc dans RustDesk (flutter/android/app/src/main/res/values/
ic_launcher_background.xml) : le logo, sombre, y reste lisible. Les icônes de l'application sont écrites
pour les cinq densités ; le script refuse de continuer si un fichier à remplacer est absent.

Nécessite Pillow (apt : python3-pil ; pip : pillow).
"""
import pathlib
import sys

from PIL import Image, ImageDraw

DENSITES = {  # dossier : (icône classique, icône adaptative, icône de notification)
    "mipmap-mdpi": (48, 108, 24),
    "mipmap-hdpi": (72, 162, 36),
    "mipmap-xhdpi": (96, 216, 48),
    "mipmap-xxhdpi": (144, 324, 72),
    "mipmap-xxxhdpi": (192, 432, 96),
}
BLANC = (255, 255, 255, 255)


def logo_a_largeur(logo: Image.Image, largeur: int) -> Image.Image:
    hauteur = max(1, round(logo.height * largeur / logo.width))
    return logo.resize((largeur, hauteur), Image.LANCZOS)


def centrer(fond: Image.Image, motif: Image.Image) -> Image.Image:
    fond.alpha_composite(motif, ((fond.width - motif.width) // 2, (fond.height - motif.height) // 2))
    return fond


def classique(logo: Image.Image, n: int) -> Image.Image:
    """Carré blanc aux angles arrondis, logo large de 74 %."""
    s = n * 4  # dessin agrandi puis réduit : bords lissés
    fond = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(fond).rounded_rectangle((0, 0, s - 1, s - 1), radius=round(s * 0.18), fill=BLANC)
    centrer(fond, logo_a_largeur(logo, round(s * 0.74)))
    return fond.resize((n, n), Image.LANCZOS)


def ronde(logo: Image.Image, n: int) -> Image.Image:
    """Disque blanc, logo large de 62 %."""
    s = n * 4
    fond = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(fond).ellipse((0, 0, s - 1, s - 1), fill=BLANC)
    centrer(fond, logo_a_largeur(logo, round(s * 0.62)))
    return fond.resize((n, n), Image.LANCZOS)


def avant_plan(logo: Image.Image, n: int) -> Image.Image:
    """Avant-plan de l'icône adaptative : transparent, logo dans la zone sûre (56 % de la largeur)."""
    return centrer(Image.new("RGBA", (n, n), (0, 0, 0, 0)), logo_a_largeur(logo, round(n * 0.56)))


def notification(logo: Image.Image, n: int) -> Image.Image:
    """Silhouette blanche (la barre d'état n'affiche qu'une forme), logo large de 92 %."""
    motif = logo_a_largeur(logo, round(n * 0.92))
    blanc = Image.new("RGBA", motif.size, (255, 255, 255, 0))
    blanc.putalpha(motif.getchannel("A"))
    return centrer(Image.new("RGBA", (n, n), (0, 0, 0, 0)), blanc)


def visuels_play(logo: Image.Image, dossier: pathlib.Path) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    icone = Image.new("RGBA", (512, 512), BLANC)
    centrer(icone, logo_a_largeur(logo, round(512 * 0.66))).convert("RGB").save(dossier / "icone-512.png")
    banniere = Image.new("RGBA", (1024, 500), BLANC)
    centrer(banniere, logo_a_largeur(logo, 420)).convert("RGB").save(dossier / "graphique-1024x500.png")


def main() -> None:
    args = [a for a in sys.argv[1:]]
    play = None
    if "--play" in args:
        i = args.index("--play")
        play = pathlib.Path(args[i + 1])
        del args[i:i + 2]
    racine = pathlib.Path(args[0] if args else ".")
    logo_chemin = pathlib.Path(args[1]) if len(args) > 1 else pathlib.Path(__file__).resolve().parent / "icone" / "logo-cdip.png"
    logo = Image.open(logo_chemin).convert("RGBA")

    if play:
        visuels_play(logo, play)
        print("visuels Google Play écrits dans", play)

    res = racine / "flutter/android/app/src/main/res"
    fichiers = []
    for dossier, (n_classique, n_adaptative, n_notification) in DENSITES.items():
        fichiers += [
            (res / dossier / "ic_launcher.png", classique(logo, n_classique)),
            (res / dossier / "ic_launcher_round.png", ronde(logo, n_classique)),
            (res / dossier / "ic_launcher_foreground.png", avant_plan(logo, n_adaptative)),
            (res / dossier / "ic_stat_logo.png", notification(logo, n_notification)),
        ]
    absents = [str(chemin) for chemin, _ in fichiers if not chemin.is_file()]
    assert not absents, "icônes de RustDesk introuvables (version différente ?) :\n  " + "\n  ".join(absents)
    for chemin, image in fichiers:
        image.save(chemin)
    print("%d icônes remplacées par le logo" % len(fichiers))


if __name__ == "__main__":
    main()
