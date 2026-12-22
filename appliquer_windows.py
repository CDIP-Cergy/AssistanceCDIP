#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 CDIP
"""
Assistance CDIP pour Windows : modifications appliquées aux sources de RustDesk (AGPL-3.0).

    RD_HOST=<hote> RD_KEY=<cle publique> python appliquer_windows.py [dossier-des-sources]

Ne reprend de appliquer.py (Android) que ce qui vaut aussi pour un ordinateur : serveur, clé publique, nom, curseur
distant, et aucune demande de mot de passe (la personne devant le PC accepte la demande par un clic). Les écrans
Android ne sont pas touchés. L'icône devient le logo CDIP (Pillow requis).
"""
import os
import pathlib
import re
import sys

from appliquer import corriger_curseur, corriger_sans_mot_de_passe, ecrire, lire


def main() -> None:
    racine = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    hote = os.environ["RD_HOST"].strip()
    cle = os.environ["RD_KEY"].strip()
    nom = os.environ.get("APP_LABEL", "Assistance CDIP").strip()
    assert re.fullmatch(r"[A-Za-z0-9.-]+(:[0-9]{1,5})?", hote), "RD_HOST invalide"
    assert re.fullmatch(r"[A-Za-z0-9+/]{43}=", cle), "RD_KEY invalide (clé ed25519 en base64, 44 caractères)"
    assert re.fullmatch(r"[A-Za-z0-9 ]{3,30}", nom), "APP_LABEL invalide"

    config = racine / "libs/hbb_common/src/config.rs"
    s = lire(config)
    s, n1 = re.subn(r'pub const RENDEZVOUS_SERVERS: &\[&str\] = &\[[^\]]*\];',
                    lambda m: 'pub const RENDEZVOUS_SERVERS: &[&str] = &["%s"];' % hote, s)
    s, n2 = re.subn(r'pub const RS_PUB_KEY: &str = "[^"]*";',
                    lambda m: 'pub const RS_PUB_KEY: &str = "%s";' % cle, s)
    s, n3 = re.subn(r'(pub static ref APP_NAME: RwLock<String> = RwLock::new\()"RustDesk"(\.to_owned\(\)\);)',
                    lambda m: m.group(1) + '"%s"' % nom + m.group(2), s)
    assert (n1, n2, n3) == (1, 1, 1), "constantes introuvables dans config.rs : version de RustDesk différente ?"
    ecrire(config, s)

    corriger_curseur(racine)
    corriger_sans_mot_de_passe(racine)

    from PIL import Image
    logo = Image.open(pathlib.Path(__file__).resolve().parent / "icone/logo-cdip.png").convert("RGBA")
    cote = max(logo.size)
    carre = Image.new("RGBA", (cote, cote), (255, 255, 255, 255))
    carre.alpha_composite(logo, ((cote - logo.width) // 2, (cote - logo.height) // 2))
    for icone in ("res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"):
        assert (racine / icone).is_file(), "icône introuvable : " + icone
        carre.save(racine / icone, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    print("modifications Windows appliquées : serveur, clé, nom « %s », acceptation par clic, icônes" % nom)


if __name__ == "__main__":
    main()
