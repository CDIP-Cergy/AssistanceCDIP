#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 CDIP
"""
Assistance CDIP : modifications appliquées aux sources de RustDesk (AGPL-3.0).

Usage, depuis un clone des sources de RustDesk (avec ses sous-modules) :

    RD_HOST=<hote> RD_KEY=<cle publique> python3 appliquer.py [dossier-des-sources]

Variables d'environnement :
  RD_HOST     hôte du serveur d'identification (sans schéma), éventuellement suivi d'un port
  RD_KEY      clé publique du serveur (ed25519, 44 caractères en base64)
  APP_LABEL   nom affiché de l'application (défaut : Assistance CDIP)
  APP_ID      identifiant de paquet Android (défaut : com.cdip.assistance)
  MIN_SDK     version minimale d'Android (défaut : 24, soit Android 7.0)

L'hôte et la clé ne sont pas publiés dans ce dépôt : ils sont fournis au moment de la compilation.

Ce que le script modifie (rien d'autre) :
  1. libs/hbb_common/src/config.rs : serveur par défaut, clé publique, nom de l'application ;
  2. flutter/android/app/build.gradle : applicationId (le namespace du code reste inchangé) et minSdkVersion
     (24 : exigé par la protection automatique de Google Play) ;
  3. flutter/android/app/src/main/AndroidManifest.xml : libellés de l'application et du service de saisie ;
  4. flutter/android/app/src/main/res/values/strings.xml : textes qui citent le nom de l'application.

Le script s'arrête avec une erreur si un motif attendu est absent : une autre version de RustDesk
demande de vérifier les modifications avant de les appliquer.
"""
import os
import pathlib
import re
import sys


def lire(chemin: pathlib.Path) -> str:
    return chemin.read_text(encoding="utf-8")


def ecrire(chemin: pathlib.Path, texte: str) -> None:
    chemin.write_text(texte, encoding="utf-8")


def main() -> None:
    racine = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    hote = os.environ["RD_HOST"].strip()
    cle = os.environ["RD_KEY"].strip()
    nom = os.environ.get("APP_LABEL", "Assistance CDIP").strip()
    paquet = os.environ.get("APP_ID", "com.cdip.assistance").strip()
    sdk_min = os.environ.get("MIN_SDK", "24").strip()

    assert re.fullmatch(r"[A-Za-z0-9.-]+(:[0-9]{1,5})?", hote), "RD_HOST invalide"
    assert re.fullmatch(r"[A-Za-z0-9+/]{43}=", cle), "RD_KEY invalide (clé ed25519 en base64, 44 caractères)"
    assert re.fullmatch(r"[A-Za-z0-9 ]{3,30}", nom), "APP_LABEL invalide (lettres, chiffres et espaces, 30 caractères au plus)"
    assert re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", paquet), "APP_ID invalide"
    assert re.fullmatch(r"2[2-9]|3[0-6]", sdk_min), "MIN_SDK invalide (22 à 36)"

    # 1. cœur Rust : serveur, clé publique, nom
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

    # 2. identifiant du paquet Android
    gradle = racine / "flutter/android/app/build.gradle"
    s = lire(gradle)
    ancien = 'applicationId "com.carriez.flutter_hbb"'
    assert s.count(ancien) == 1, "applicationId introuvable dans build.gradle"
    s = s.replace(ancien, 'applicationId "%s"' % paquet)
    assert s.count("minSdkVersion 22") == 1, "minSdkVersion introuvable dans build.gradle"
    ecrire(gradle, s.replace("minSdkVersion 22", "minSdkVersion %s" % sdk_min))

    # 3. libellés du manifeste
    manifeste = racine / "flutter/android/app/src/main/AndroidManifest.xml"
    s = lire(manifeste)
    assert s.count('android:label="RustDesk Input"') == 1 and s.count('android:label="RustDesk"') == 1, \
        "libellés introuvables dans AndroidManifest.xml"
    s = s.replace('android:label="RustDesk Input"', 'android:label="%s (saisie)"' % nom)
    s = s.replace('android:label="RustDesk"', 'android:label="%s"' % nom)
    ecrire(manifeste, s)

    # 4. textes de l'application
    textes = racine / "flutter/android/app/src/main/res/values/strings.xml"
    s = lire(textes)
    assert "RustDesk" in s, "strings.xml inattendu"
    ecrire(textes, s.replace("RustDesk", nom))

    print("modifications appliquées : serveur, clé, nom « %s », paquet %s, Android %s minimum" % (nom, paquet, sdk_min))


if __name__ == "__main__":
    main()
