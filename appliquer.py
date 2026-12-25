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
  4. flutter/android/app/src/main/res/values/strings.xml : textes qui citent le nom de l'application ;
  5. flutter/lib/models/server_model.dart : démarrage du service simplifié pour les personnes âgées (voir
     corriger_demarrage_service) : aucune demande de dossier, saisie à distance proposée dès le démarrage ;
  6. notification du service, message au démarrage et textes français (src/lang/fr.rs) : nom de l'application ;
  7. flutter/lib/models/peer_tab_model.dart et flutter/lib/mobile/pages/settings_page.dart : application sans compte
     (ni carnet d'adresses, ni appareils accessibles, ni connexion) ;
  8. rubrique et fenêtre « À propos », lien « Propulsé par », bandeau de mise à jour : plus de mention ni de lien du
     site de l'éditeur, seulement la mention légale que la licence AGPL-3.0 impose ;
  9. flutter/lib/mobile/pages/settings_page.dart : réglages réseau et avancés retirés, version affichée propre à
     l'application (variable VERSION_LABEL) ;
 10. libs/hbb_common/src/config.rs : « Afficher le curseur distant » et « Suivre le curseur distant » activés par défaut ;
 11. flutter/lib/models/server_model.dart et flutter/lib/mobile/pages/home_page.dart : service de partage d'écran
     démarré dès l'ouverture de l'application (« Capture de l'écran » activée après l'accord d'Android).
 12. flutter/lib/mobile/pages/home_page.dart : barre du bas réduite à « Partage d'écran » et « Paramètres » (ni
     « Connexion » ni « Discussion »).
 13. flutter/android/.../MainActivity.kt, flutter/lib/models/server_model.dart et home_page.dart : l'application annonce
     son identifiant au serveur d'assistance avec l'identifiant machine que l'application de gestion de la tablette
     (propriétaire de l'appareil) lui confie dans sa configuration gérée (clés id_materiel et mac_materiel) : la
     plateforme des aidants n'a plus à le saisir. Sans cette configuration, rien n'est envoyé.
 14. flutter/lib/mobile/pages/server_page.dart : plus de fenêtre d'avertissement anti-escroquerie au démarrage du service
     (bouton « Démarrer le service » et ligne « Capture de l'écran ») : le service démarre directement.
 15. libs/hbb_common/src/config.rs : plus de mot de passe ; la personne devant la tablette accepte la demande de
     connexion (mode d'acceptation par clic imposé, aucun mot de passe affiché ni demandé). Ni accès direct par adresse
     IP ni découverte sur le réseau local.
 16. flutter/lib/mobile/pages/home_page.dart et server_page.dart : interface à gros boutons, bouton « Accueil » en haut
     à droite (le coin gauche est pris par le bouton d'accueil flottant de Facilotab), textes agrandis, état et identifiant en grand, deux autorisations en évidence.
 17. flutter/lib/models/server_model.dart : arrêt automatique du partage d'écran 3 minutes après la fin d'une prise de
     contrôle (plus aucun aidant connecté) ; l'icône flottante de bordure disparaît avec le service et l'application
     se ferme.
 18. flutter/lib/mobile/pages/settings_page.dart et flutter/lib/models/server_model.dart : page « Paramètres » réduite à
     la langue, au thème et à « À propos » ; fenêtre « Acceptez-vous ? » avec de gros boutons « Refuser » et « Accepter ».
 19. flutter/android/.../MainService.kt : à chaque demande de prise de contrôle, l'application passe d'elle-même au premier
     plan, en plein écran, au lieu de laisser seulement une petite notification en haut de l'écran.
 20. flutter/android/.../common.kt : quand une autorisation est demandée dans les réglages d'Android (affichage
     par-dessus les autres applications, saisie à distance), l'application revient d'elle-même au premier plan
     dès qu'elle est accordée, sans que la personne ait à toucher « Retour » plusieurs fois.
 21. flutter/lib/mobile/pages/server_page.dart : page de partage d'écran sans défilement (demande et autorisations côte
     à côte en paysage, titres de cartes retirés, contenu réduit plutôt que coupé) et un seul bouton rouge pendant une
     prise de contrôle, « Arrêter le partage » ; le bouton « Déconnecter » est retiré.
 22. src/lang/fr.rs, en.rs, de.rs, flutter/android/app/src/main/res/values*/strings.xml et AndroidManifest.xml : les textes
     de l'interface ajoutés ci-dessus passent par translate() (clés « cdip_… ») avec leurs versions française, anglaise et
     allemande ; description et libellé du service de saisie traduits dans les réglages d'accessibilité d'Android.
 23. flutter/android/.../common.kt, PermissionRequestTransparentActivity.kt, MainService.kt et server_page.dart : plus
     d'écran noir chez l'aidant. Tant que la fenêtre « Démarrer l'enregistrement ou la diffusion ? » d'Android est
     ouverte, l'application ne se remet plus d'elle-même au premier plan (la fenêtre restait cachée derrière) ; si un
     aidant est accepté alors que la capture n'est pas autorisée, la fenêtre est redemandée et l'image part dès qu'elle
     est acceptée ; la tablette affiche « Votre écran n'est pas encore partagé » au lieu de « Prêt ».
 24. flutter/android/.../MainActivity.kt, FloatingWindowService.kt, MainService.kt, common.kt et home_page.dart : le
     bouton « Accueil » ouvre l'écran d'accueil de la tablette au lieu de revenir à l'application précédente, et
     « Arrêter le service » de l'icône flottante arrête le service même quand l'interface est fermée.
 25. flutter/android/.../MainService.kt : tant qu'un aidant est connecté, la capture démarre dès que la fenêtre
     d'Android est acceptée, même si une première fenêtre a été refermée.
 26. src/server/connection.rs et src/server/connection/cdip_autorisation.rs : une demande de prise de contrôle doit
     être autorisée par le serveur d'assistance (https://<RD_HOST>/autorisation-assistance) ; il est interrogé avant
     toute fenêtre et donne le nom et l'identifiant affichés. Sans son accord, ou s'il est injoignable, la demande est
     refusée.
 27. libs/hbb_common/src/config.rs : application en réception seule (aucune prise de main sur un autre appareil).
 28. flutter/android/.../MainService.kt : image entière dès la première prise de contrôle (Android 14 et plus) : quand la
     taille de l'image change, la recopie d'écran n'est relancée qu'une fois l'ancienne réellement arrêtée par Android.
 29. libs/scrap/src/common/android.rs, libs/scrap/src/android/ffi.rs et flutter/android/.../MainService.kt : image nette
     après une rotation de la tablette : une image de la nouvelle orientation n'est plus lue avec les dimensions de
     l'ancienne, et la dernière image de l'écran n'est plus perdue quand l'écran ne bouge plus.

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


def remplacer_une_fois(texte: str, ancien: str, nouveau: str, etiquette: str) -> str:
    assert texte.count(ancien) == 1, "motif introuvable ou multiple dans server_model.dart : " + etiquette
    return texte.replace(ancien, nouveau)


def corriger_demarrage_service(racine: pathlib.Path) -> None:
    """Démarrage du service d'assistance sans question de dossier, saisie à distance proposée d'emblée.

    RustDesk 1.5.3 demande, à chaque premier démarrage du service, de choisir un dossier pour les journaux
    puis un dossier de partage de fichiers, et remet la saisie à distance sur « non » à chaque lancement.
    Pour une personne âgée seule devant sa tablette, ce parcours est un obstacle : ici,
      - le dossier de partage de fichiers est celui de l'application (espace de travail), préparé sans question ;
      - les journaux dans un dossier choisi par l'utilisateur ne sont pas activés (il reste les journaux système) ;
      - la saisie à distance est autorisée par défaut ;
      - si le service d'accessibilité Android (qui exécute la saisie) n'est pas encore activé, l'explication et le
        bouton qui ouvre ses réglages s'affichent d'eux-mêmes après le démarrage du service.
    """
    chemin = racine / "flutter/lib/models/server_model.dart"
    s = chemin.read_text(encoding="utf-8")
    s = remplacer_une_fois(
        s,
        "      if (isAndroid) {\n"
        "        try {\n"
        "          await AndroidDocuments.requireLogFolder();\n"
        "          await showAndroidFileTransferSetup(gFFI);\n"
        "        } catch (_) {\n"
        "          debugPrint('Folder setup failed; continuing service startup');\n"
        "        }\n"
        "      }\n",
        "      if (isAndroid) {\n"
        "        try {\n"
        "          // Assistance CDIP : dossier de partage de l'application, sans rien demander\n"
        "          await AndroidDocuments.workspace(share: true);\n"
        "        } catch (_) {\n"
        "          debugPrint('Folder setup failed; continuing service startup');\n"
        "        }\n"
        "      }\n",
        "demande de dossier",
    )
    s = remplacer_une_fois(
        s,
        "    // Initial keyboard status is off on mobile\n"
        "    if (isMobile) {\n"
        "      bind.mainSetOption(key: kOptionEnableKeyboard, value: 'N');\n"
        "    }\n",
        "    // Assistance CDIP : saisie a distance autorisee par defaut (l'etat reel depend du service d'accessibilite)\n"
        "    if (isMobile) {\n"
        "      bind.mainSetOption(key: kOptionEnableKeyboard, value: 'Y');\n"
        "    }\n",
        "saisie par défaut",
    )
    s = remplacer_une_fois(
        s,
        "    await bind.mainStartService();\n"
        "    updateClientState();\n"
        "    if (isAndroid) {\n"
        "      androidUpdatekeepScreenOn();\n"
        "    }\n",
        "    await bind.mainStartService();\n"
        "    updateClientState();\n"
        "    if (isAndroid) {\n"
        "      androidUpdatekeepScreenOn();\n"
        "    }\n"
        "    // Assistance CDIP : saisie a distance pas encore activee -> explication et acces direct aux reglages\n"
        "    if (isAndroid && !_inputOk) {\n"
        "      Future.delayed(const Duration(seconds: 2), () {\n"
        "        if (_isStart && !_inputOk && parent.target != null) {\n"
        "          showInputWarnAlert(parent.target!);\n"
        "        }\n"
        "      });\n"
        "    }\n",
        "invite de la saisie après démarrage",
    )
    chemin.write_text(s, encoding="utf-8")


def corriger_noms_visibles(racine: pathlib.Path, nom: str) -> None:
    """Remplace « RustDesk » par le nom de l'application dans ce que voit l'utilisateur de la tablette :
    titre et canal de la notification du service, message au démarrage de la tablette, textes français."""
    kt = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb"
    service = kt / "MainService.kt"
    s = lire(service)
    s = remplacer_exactement(s, 'const val DEFAULT_NOTIFY_TITLE = "RustDesk"',
                             'const val DEFAULT_NOTIFY_TITLE = "%s"' % nom, "titre de la notification")
    s = remplacer_exactement(s, 'val channelName = "RustDesk Service"', 'val channelName = "%s"' % nom, "nom du canal")
    s = remplacer_exactement(s, 'description = "RustDesk Service Channel"',
                             'description = "%s"' % nom, "description du canal")
    ecrire(service, s)

    demarrage = kt / "BootReceiver.kt"
    s = lire(demarrage)
    s = remplacer_exactement(s, '"RustDesk is Open"', '"%s"' % nom, "message au démarrage")
    ecrire(demarrage, s)

    # textes français : seulement la partie « valeur » de chaque couple ("clé", "valeur"),
    # la clé étant le texte anglais qui sert de repère
    fr = racine / "src/lang/fr.rs"
    lignes = lire(fr).split("\n")
    n = 0
    for i, ligne in enumerate(lignes):
        m = re.match(r'^(\s*\(")((?:[^"\\]|\\.)*)(", ")((?:[^"\\]|\\.)*)("\),?\s*)$', ligne)
        if m and "RustDesk" in m.group(4):
            lignes[i] = m.group(1) + m.group(2) + m.group(3) + m.group(4).replace("RustDesk", nom) + m.group(5)
            n += 1
    assert n >= 10, "textes français introuvables dans fr.rs (%d)" % n
    ecrire(fr, "\n".join(lignes))


def corriger_sans_compte(racine: pathlib.Path) -> None:
    """Application utilisable sans aucun compte : plus de carnet d'adresses, plus d'« appareils accessibles »,
    plus de connexion à un compte dans les réglages.

    Le carnet d'adresses et les appareils accessibles (4e et 5e icônes de l'onglet Connexion) ne servent qu'avec un
    compte du serveur public de RustDesk et affichent un bouton « Connexion » : inutiles pour l'assistance à distance.
    """
    modele = racine / "flutter/lib/models/peer_tab_model.dart"
    s = lire(modele)
    s = remplacer_exactement(s, "    !(bind.isDisableAb() || bind.isDisableAccount()),\n",
                             "    false, // Assistance CDIP : pas de carnet d'adresses (aucun compte)\n", "carnet d'adresses")
    s = remplacer_exactement(s, "    !(bind.isDisableGroupPanel() || bind.isDisableAccount()),\n",
                             "    false, // Assistance CDIP : pas d'appareils accessibles (aucun compte)\n", "appareils accessibles")
    ecrire(modele, s)

    reglages = racine / "flutter/lib/mobile/pages/settings_page.dart"
    s = lire(reglages)
    assert s.count("bind.isDisableAccount()") == 2, "sections de compte introuvables dans settings_page.dart"
    ecrire(reglages, s.replace("bind.isDisableAccount()", "true"))


MENTION_LEGALE = ("Licence GNU AGPL v3, sans garantie. Basé sur RustDesk (© Purslane Ltd.). "
                  "Code source : github.com/CDIP-Cergy/AssistanceCDIP")
URL_SOURCES = "https://github.com/CDIP-Cergy/AssistanceCDIP"


def corriger_a_propos(racine: pathlib.Path, hote: str) -> None:
    """Plus aucune mention ni lien du site de l'éditeur dans l'application ; seule reste la mention légale que
    la licence AGPL-3.0 impose d'afficher (licence, absence de garantie, attribution, accès au code source).

    - réglages : rubrique « À propos » (lien du site) et fenêtre « À propos » ; la déclaration de confidentialité
      mène à la page du serveur du CDIP (https://<RD_HOST>/confidentialite.html : l'hôte vient de la variable
      d'environnement RD_HOST, il n'est pas écrit dans ce dépôt) ;
    - lien « Propulsé par … » (common.dart) masqué ;
    - bandeau de mise à jour qui renvoie vers le site de l'éditeur : retiré (les mises à jour passent par Google Play).
    """
    reglages = racine / "flutter/lib/mobile/pages/settings_page.dart"
    s = lire(reglages)
    s = remplacer_exactement(
        s, "\nconst url = 'https://rustdesk.com/';\n",
        "\nconst url = '%s';\n"
        "// Assistance CDIP : mention legale traduite ({app} = nom du logiciel d'origine, que translate() ne doit pas remplacer)\n"
        "String _mentionLegale() =>\n"
        "    translate('cdip_legal_notice').replaceAll('{app}', 'RustDesk');\n" % URL_SOURCES, "adresse de la page À propos")
    s = remplacer_exactement(s, "              const url = 'https://rustdesk.com/';\n",
                             "              const url = '%s';\n" % URL_SOURCES, "adresse de la fenêtre À propos")
    assert s.count("Text('rustdesk.com',") == 2, "texte du site introuvable dans settings_page.dart"
    s = s.replace("Text('rustdesk.com',", "Text(_mentionLegale(),")
    s = remplacer_exactement(
        s,
        "                  launchUrlString('https://rustdesk.com/privacy.html'),\n",
        "                  launchUrlString('https://%s/confidentialite.html'),\n" % hote,
        "déclaration de confidentialité")
    s = remplacer_exactement(s, "translate('About RustDesk')", "translate('About')", "titre de la fenêtre À propos")
    ecrire(reglages, s)

    commun = racine / "flutter/lib/common.dart"
    s = lire(commun)
    s = remplacer_exactement(
        s, "  if (bind.mainGetBuildinOption(key: \"hide-powered-by-me\") == 'Y') {\n",
        "  if (true) {\n", "lien Propulsé par")
    ecrire(commun, s)

    connexion = racine / "flutter/lib/mobile/pages/connection_page.dart"
    s = lire(connexion)
    s = remplacer_exactement(s, "    return updateUrl.isEmpty\n",
                             "    return true // Assistance CDIP : mises à jour par Google Play\n", "bandeau de mise à jour")
    ecrire(connexion, s)


def corriger_reglages(racine: pathlib.Path, etiquette: str) -> None:
    """Page « Paramètres » épurée et numéro de version propre à l'application.

    - Les réglages réseau (serveur d'identification et de relais, proxy, WebSocket, « hole punching »), l'accès direct
      par adresse IP, la double authentification et les améliorations n'ont pas à être modifiables par la personne
      aidée : un changement du serveur couperait l'assistance. On active pour cela l'option « réglages désactivés »
      de RustDesk, qui retire aussi le bouton d'import de configuration par QR code.
    - La version affichée n'est plus celle de RustDesk mais celle de l'application (variable VERSION_LABEL).
    """
    reglages = racine / "flutter/lib/mobile/pages/settings_page.dart"
    s = lire(reglages)
    assert s.count("bind.isDisableSettings()") == 2, "bind.isDisableSettings() introuvable dans settings_page.dart"
    s = s.replace("bind.isDisableSettings()", "true")
    if etiquette:
        s = remplacer_exactement(s, 'translate("Version: ") + version', 'translate("Version: ") + \'%s\'' % etiquette,
                                 "version de la rubrique À propos")
        s = remplacer_exactement(s, "Text('Version: $version')", "Text('Version: %s')" % etiquette,
                                 "version de la fenêtre À propos")
    ecrire(reglages, s)


def corriger_curseur(racine: pathlib.Path) -> None:
    """« Afficher le curseur distant » et « Suivre le curseur distant » activés par défaut.

    Ces deux options d'affichage de session sont lues dans les valeurs par défaut de l'utilisateur
    (UserDefaultConfig) : sans valeur enregistrée, elles valent « Y ». Une personne qui les désactive garde sa
    préférence (la valeur enregistrée est alors « N » ou vide).
    """
    config = racine / "libs/hbb_common/src/config.rs"
    s = lire(config)
    assert "show_remote_cursor\" | \"follow_remote_cursor" not in s, "curseur distant déjà modifié dans config.rs"
    s = remplacer_exactement(
        s,
        "            keys::OPTION_TRACKPAD_SPEED => self.get_num_string(key, 100, 10, 1000),\n",
        "            keys::OPTION_TRACKPAD_SPEED => self.get_num_string(key, 100, 10, 1000),\n"
        "            \"show_remote_cursor\" | \"follow_remote_cursor\" => self.get_string(key, \"Y\", vec![\"\", \"N\"]),\n",
        "valeurs par défaut du curseur distant")
    ecrire(config, s)


def corriger_demarrage_auto(racine: pathlib.Path) -> None:
    """Service de partage d'écran démarré dès l'ouverture de l'application.

    Sans service démarré, la tablette accepte la connexion de l'aidant mais n'envoie aucune image : l'aidant reste
    devant un écran noir. Ici, à l'ouverture de l'application (une fois par lancement), si le service ne tourne pas
    déjà, il démarre seul, sans la fenêtre d'avertissement de RustDesk : il ne reste à la personne qu'à accepter la
    demande de capture d'écran d'Android, qu'aucune application ne peut contourner. « Capture de l'écran » est alors
    activée. Si la personne refuse, le service s'arrête et le bouton « Démarrer le service » reste disponible.
    """
    modele = racine / "flutter/lib/models/server_model.dart"
    s = lire(modele)
    s = remplacer_exactement(
        s,
        "  /// Stop the screen sharing service.\n",
        "  // Assistance CDIP : demarrage automatique du service a l'ouverture de l'application (une fois par lancement)\n"
        "  static bool _demarrageAutoFait = false;\n"
        "  Future<void> demarrerAutomatiquement() async {\n"
        "    if (!isAndroid || _demarrageAutoFait) return;\n"
        "    _demarrageAutoFait = true;\n"
        "    // service deja en marche (application rouverte) : Android le signale par on_state_changed\n"
        "    await parent.target?.invokeMethod(\"check_service\");\n"
        "    await Future.delayed(const Duration(milliseconds: 1500));\n"
        "    if (_isStart) return;\n"
        "    try {\n"
        "      await AndroidDocuments.workspace(share: true);\n"
        "    } catch (_) {\n"
        "      debugPrint('Folder setup failed; continuing service startup');\n"
        "    }\n"
        "    await checkRequestNotificationPermission();\n"
        "    if (bind.mainGetLocalOption(key: kOptionDisableFloatingWindow) != 'Y') {\n"
        "      await checkFloatingWindowPermission();\n"
        "    }\n"
        "    if (!_isStart) {\n"
        "      await startService();\n"
        "    }\n"
        "  }\n"
        "\n"
        "  /// Stop the screen sharing service.\n",
        "démarrage automatique du service (server_model.dart)")
    ecrire(modele, s)

    accueil = racine / "flutter/lib/mobile/pages/home_page.dart"
    s = lire(accueil)
    s = remplacer_exactement(
        s,
        "  void initState() {\n"
        "    super.initState();\n"
        "    initPages();\n"
        "  }\n",
        "  void initState() {\n"
        "    super.initState();\n"
        "    initPages();\n"
        "    // Assistance CDIP : partage d'ecran demarre des l'ouverture de l'application\n"
        "    if (isAndroid) {\n"
        "      WidgetsBinding.instance.addPostFrameCallback((_) {\n"
        "        gFFI.serverModel.demarrerAutomatiquement();\n"
        "      });\n"
        "    }\n"
        "  }\n",
        "démarrage automatique du service (home_page.dart)")
    ecrire(accueil, s)


def corriger_onglets(racine: pathlib.Path) -> None:
    """Barre du bas : seulement « Partage d'écran » et « Paramètres ». L'onglet « Connexion » (se connecter à un autre
    appareil) et l'onglet « Discussion » n'ont pas d'usage dans une application qui ne fait que partager l'écran de la
    tablette. Rien d'autre ne les appelle : seul settings_page.dart demande un rafraîchissement des onglets."""
    accueil = racine / "flutter/lib/mobile/pages/home_page.dart"
    s = lire(accueil)
    s = remplacer_exactement(
        s,
        "    _pages.clear();\n"
        "    if (!bind.isIncomingOnly()) {\n"
        "      _pages.add(ConnectionPage(\n"
        "        appBarActions: [],\n"
        "      ));\n"
        "    }\n"
        "    if (isAndroid && !bind.isOutgoingOnly()) {\n"
        "      _chatPageTabIndex = _pages.length;\n"
        "      _pages.addAll([ChatPage(type: ChatPageType.mobileMain), ServerPage()]);\n"
        "    }\n"
        "    _pages.add(SettingsPage());\n",
        "    _pages.clear();\n"
        "    // Assistance CDIP : seulement « Partage d'ecran » et « Parametres » (ni Connexion ni Discussion)\n"
        "    if (isAndroid && !bind.isOutgoingOnly()) {\n"
        "      _pages.add(ServerPage());\n"
        "    }\n"
        "    _pages.add(SettingsPage());\n",
        "onglets de la barre du bas (home_page.dart)")
    ecrire(accueil, s)


def corriger_annonce_identifiant(racine: pathlib.Path, hote: str, version: str) -> None:
    """L'application annonce son identifiant au serveur d'assistance.

    Android : une méthode « cdip_materiel » lit la configuration gérée (RestrictionsManager) que l'application de gestion
    de la tablette dépose pour ce paquet : clés id_materiel et mac_materiel. Dart : au démarrage, l'identifiant de
    l'appareil est envoyé avec ces deux valeurs par un POST HTTPS vers l'adresse du serveur d'assistance (celle de
    RD_HOST, injectée ici : elle n'est écrite dans aucun fichier du dépôt). Nouvel essai en cas d'échec réseau."""
    nom_hote = hote.split(":")[0]
    assert re.fullmatch(r"[A-Za-z0-9.-]+", nom_hote), "hôte invalide pour l'annonce de l'identifiant"
    assert re.fullmatch(r"[0-9A-Za-z.+-]{0,20}", version), "version invalide"

    # Kotlin : lecture de la configuration gérée
    activite = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/MainActivity.kt"
    s = lire(activite)
    assert "cdip_materiel" not in s, "annonce de l'identifiant déjà appliquée (MainActivity.kt)"
    s = remplacer_exactement(
        s,
        '                "check_service" -> {\n',
        '                "cdip_materiel" -> {\n'
        "                    // Assistance CDIP : identifiant machine confie par l'application de gestion (configuration geree)\n"
        "                    val restrictions = (getSystemService(Context.RESTRICTIONS_SERVICE)\n"
        "                        as android.content.RestrictionsManager).applicationRestrictions\n"
        "                    result.success(mapOf(\n"
        '                        "serie" to (restrictions.getString("id_materiel") ?: ""),\n'
        '                        "mac" to (restrictions.getString("mac_materiel") ?: "")\n'
        "                    ))\n"
        "                }\n"
        '                "check_service" -> {\n',
        "lecture de la configuration gérée (MainActivity.kt)")
    ecrire(activite, s)

    # Dart : annonce de l'identifiant
    modele = racine / "flutter/lib/models/server_model.dart"
    s = lire(modele)
    assert "annoncerIdentifiant" not in s, "annonce de l'identifiant déjà appliquée (server_model.dart)"
    s = remplacer_exactement(
        s,
        "import 'dart:convert';\n",
        "import 'dart:convert';\n"
        "import 'dart:io' show HttpClient, ContentType;\n"
        "import 'package:flutter/services.dart' show MethodChannel;\n",
        "imports de l'annonce de l'identifiant (server_model.dart)")
    s = remplacer_exactement(
        s,
        "  /// Stop the screen sharing service.\n",
        "  static bool _annonceIdentifiantFaite = false;\n"
        "\n"
        "  /// Assistance CDIP : annonce l'identifiant de la tablette au serveur, avec l'identifiant machine que l'application\n"
        "  /// de gestion lui a confie. Sans cet identifiant machine, rien n'est envoye.\n"
        "  Future<void> annoncerIdentifiant() async {\n"
        "    if (!isAndroid || _annonceIdentifiantFaite) return;\n"
        "    _annonceIdentifiantFaite = true;\n"
        "    try {\n"
        "      final materiel = await const MethodChannel('mChannel').invokeMethod('cdip_materiel');\n"
        "      if (materiel is! Map) return;\n"
        "      final serie = (materiel['serie'] ?? '').toString().trim();\n"
        "      if (serie.isEmpty) return;\n"
        "      final mac = (materiel['mac'] ?? '').toString().trim();\n"
        "      for (var essai = 0; essai < 10; essai++) {\n"
        "        final id = (await bind.mainGetMyId()).replaceAll(' ', '');\n"
        "        if (RegExp(r'^[0-9]{9,10}$').hasMatch(id) && await _posterIdentifiant(serie, mac, id)) return;\n"
        "        await Future.delayed(Duration(seconds: 15 * (essai + 1)));\n"
        "      }\n"
        "    } catch (e) {\n"
        "      debugPrint('Assistance CDIP : identifiant non annonce : $e');\n"
        "    }\n"
        "  }\n"
        "\n"
        "  Future<bool> _posterIdentifiant(String serie, String mac, String id) async {\n"
        "    final client = HttpClient()..connectionTimeout = const Duration(seconds: 10);\n"
        "    try {\n"
        "      final requete = await client.postUrl(Uri.parse('https://" + nom_hote + "/identifiant-assistance'));\n"
        "      requete.headers.contentType = ContentType('application', 'x-www-form-urlencoded', charset: 'utf-8');\n"
        "      requete.write(Uri(queryParameters: {'serie': serie, 'mac': mac, 'id': id, 'version': '" + version + "'}).query);\n"
        "      final reponse = await requete.close().timeout(const Duration(seconds: 15));\n"
        "      await reponse.drain();\n"
        "      return reponse.statusCode == 200;\n"
        "    } catch (_) {\n"
        "      return false;\n"
        "    } finally {\n"
        "      client.close(force: true);\n"
        "    }\n"
        "  }\n"
        "\n"
        "  /// Stop the screen sharing service.\n",
        "annonce de l'identifiant (server_model.dart)")
    ecrire(modele, s)

    # Dart : appel au démarrage, juste après le démarrage automatique du service
    accueil = racine / "flutter/lib/mobile/pages/home_page.dart"
    s = lire(accueil)
    assert "annoncerIdentifiant" not in s, "annonce de l'identifiant déjà appliquée (home_page.dart)"
    s = remplacer_exactement(
        s,
        "        gFFI.serverModel.demarrerAutomatiquement();\n",
        "        gFFI.serverModel.demarrerAutomatiquement();\n"
        "        gFFI.serverModel.annoncerIdentifiant();\n",
        "annonce de l'identifiant (home_page.dart)")
    ecrire(accueil, s)


def corriger_avertissement(racine: pathlib.Path) -> None:
    """Plus de fenêtre d'avertissement anti-escroquerie. RustDesk l'affiche à chaque démarrage manuel du service quand
    aucun compte n'est connecté, ce qui est toujours le cas ici : la personne aidée, qui connaît son aidant, y voyait
    un message alarmant. Les deux endroits (bouton « Démarrer le service », ligne « Capture de l'écran ») passent par
    showScamWarning() : elle démarre maintenant le service directement, sans fenêtre."""
    page = racine / "flutter/lib/mobile/pages/server_page.dart"
    s = lire(page)
    s = remplacer_exactement(
        s,
        "void showScamWarning(BuildContext context, ServerModel serverModel) {\n"
        "  showDialog(\n"
        "    context: context,\n"
        "    builder: (BuildContext context) {\n"
        "      return ScamWarningDialog(serverModel: serverModel);\n"
        "    },\n"
        "  );\n"
        "}\n",
        "void showScamWarning(BuildContext context, ServerModel serverModel) {\n"
        "  // Assistance CDIP : pas d'avertissement anti-escroquerie, le service demarre directement\n"
        "  serverModel.toggleService();\n"
        "}\n",
        "avertissement anti-escroquerie (server_page.dart)")
    ecrire(page, s)


def corriger_sans_mot_de_passe(racine: pathlib.Path) -> None:
    """Plus de mot de passe : la personne devant la tablette accepte la demande de connexion en appuyant sur « Accepter ».

    Le mode d'acceptation « approve-mode » vaut « click » et ne peut plus être changé : aucun mot de passe n'est
    demandé ni affiché, et un mot de passe saisi par un tiers n'ouvre rien. Dans la table des réglages imposés
    (OVERWRITE_SETTINGS), qui l'emporte sur les valeurs par défaut et sur le fichier de configuration de l'utilisateur.

    Dans la même table : pas d'accès direct par adresse IP ni de réponse à la découverte sur le réseau local."""
    config = racine / "libs/hbb_common/src/config.rs"
    s = lire(config)
    assert '"approve-mode"' not in s, "mode d'acceptation déjà modifié dans config.rs"
    s = remplacer_exactement(
        s,
        "    pub static ref OVERWRITE_SETTINGS: RwLock<HashMap<String, String>> = Default::default();\n",
        "    pub static ref OVERWRITE_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([\n"
        "        (\"approve-mode\".to_string(), \"click\".to_string()),\n"
        "        (\"direct-server\".to_string(), \"N\".to_string()),\n"
        "        (\"enable-lan-discovery\".to_string(), \"N\".to_string()),\n"
        "    ]));\n",
        "mode d'acceptation par clic (config.rs)")
    ecrire(config, s)


def _remplacer_entre(texte: str, debut: str, fin: str, nouveau: str, etiquette: str) -> str:
    """Remplace tout ce qui est entre deux repères (début compris, fin exclue)."""
    assert texte.count(debut) == 1 and texte.count(fin) == 1, "repères introuvables ou multiples : " + etiquette
    i = texte.index(debut)
    j = texte.index(fin)
    assert i < j, "repères dans le mauvais ordre : " + etiquette
    return texte[:i] + nouveau + texte[j:]


DART_SERVICE_ARRETE = r'''class ServiceNotRunningNotification extends StatelessWidget {
  ServiceNotRunningNotification({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final serverModel = Provider.of<ServerModel>(context);

    return PaddingCard(
        title: translate('cdip_service_stopped'),
        titleIcon: const Icon(Icons.warning_amber_sharp,
            color: Colors.redAccent, size: 32),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(translate('cdip_service_stopped_tip'),
                    style: const TextStyle(fontSize: 20))
                .marginOnly(bottom: 16),
            SizedBox(
                width: double.infinity,
                height: 84,
                child: ElevatedButton.icon(
                    icon: const Icon(Icons.play_arrow, size: 40),
                    onPressed: () {
                      serverModel.toggleService();
                    },
                    label: Text(translate('cdip_start_sharing'),
                        style: const TextStyle(
                            fontSize: 26, fontWeight: FontWeight.bold)))),
          ],
        ));
  }
}

'''

DART_SERVER_INFO = r'''class ServerInfo extends StatelessWidget {
  final model = gFFI.serverModel;

  ServerInfo({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final serverModel = Provider.of<ServerModel>(context);

    const Color colorPositive = Colors.green;
    const Color colorNegative = Colors.red;
    const double iconSize = 36;
    const TextStyle textStyleStatus =
        TextStyle(fontSize: 22, fontWeight: FontWeight.bold);

    void copyToClipboard(String value) {
      Clipboard.setData(ClipboardData(text: value));
      showToast(translate('Copied'));
    }

    Widget ConnectionStateNotification() {
      if (serverModel.connectStatus == -1) {
        return Row(children: [
          const Icon(Icons.warning_amber_sharp,
                  color: colorNegative, size: iconSize)
              .marginOnly(right: 15),
          Expanded(
              child: Text(translate('cdip_not_ready'),
                  style: textStyleStatus))
        ]);
      } else if (serverModel.connectStatus == 0) {
        return Row(children: [
          SizedBox(width: 32, height: 32, child: CircularProgressIndicator())
              .marginOnly(left: 2, right: 17),
          Expanded(
              child: Text(translate('cdip_connecting'), style: textStyleStatus))
        ]);
      } else {
        return Row(children: [
          const Icon(Icons.check_circle, color: colorPositive, size: iconSize)
              .marginOnly(right: 15),
          Expanded(
              child: Text(translate('cdip_ready'),
                  style: textStyleStatus))
        ]);
      }
    }

    Widget blocIdentifiant(CrossAxisAlignment alignement) {
      return Column(
          crossAxisAlignment: alignement,
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(translate('cdip_your_id'),
                style: const TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                    color: Colors.grey)),
            Row(mainAxisSize: MainAxisSize.min, children: [
              Text(
                model.serverId.value.text,
                style: const TextStyle(fontSize: 40, fontWeight: FontWeight.bold),
              ),
              IconButton(
                  iconSize: 40,
                  icon: const Icon(Icons.copy_outlined),
                  onPressed: () {
                    copyToClipboard(model.serverId.value.text.trim());
                  })
            ]),
          ]);
    }

    // en paysage : état à gauche, identifiant à droite sur la même ligne, pour laisser la place
    // à la demande de prise de contrôle (boutons « Refuser » / « Accepter ») sans défiler
    final paysage =
        MediaQuery.of(context).orientation == Orientation.landscape;
    return PaddingCard(
        title: paysage ? null : translate('cdip_your_device'),
        child: paysage
            ? Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
                Expanded(child: ConnectionStateNotification()),
                const SizedBox(width: 24),
                blocIdentifiant(CrossAxisAlignment.end),
              ])
            : Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  ConnectionStateNotification().marginOnly(bottom: 16),
                  blocIdentifiant(CrossAxisAlignment.start),
                ],
              ));
  }
}

'''

DART_AUTORISATIONS = r'''    return PaddingCard(
        title: MediaQuery.of(context).orientation == Orientation.landscape
            ? null
            : translate('cdip_permissions'),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          if (serverModel.mediaOk && !hideStopService)
            SizedBox(
                    width: double.infinity,
                    height: 72,
                    child: ElevatedButton.icon(
                        style: ButtonStyle(
                            backgroundColor:
                                MaterialStateProperty.all(Colors.red)),
                        icon: const Icon(Icons.stop, size: 40),
                        onPressed: serverModel.toggleService,
                        label: Text(translate('cdip_stop_sharing'),
                            style: const TextStyle(
                                fontSize: 26, fontWeight: FontWeight.bold))))
                .marginOnly(bottom: 12),
          if (!hideStopService || !serverModel.mediaOk)
            PermissionRow(translate('cdip_see_screen'), serverModel.mediaOk,
                serverModel.toggleService),
          PermissionRow(translate('cdip_allow_helper'),
              serverModel.inputOk, serverModel.toggleInput),
          ExpansionTile(
            tilePadding: EdgeInsets.zero,
            title: Text(translate('cdip_other_permissions'),
                style: const TextStyle(fontSize: 22)),
            children: [
              PermissionRow(
                translate("Transfer file"),
                serverModel.fileOk,
                serverModel.toggleFile,
                enabled: !permissionChangeLocked,
              ),
              if (isAndroid &&
                  !bind.isDisableSettings() &&
                  !bind.isOutgoingOnly() &&
                  bind.mainGetBuildinOption(key: kOptionHideSecuritySetting) !=
                      'Y')
                ListTile(
                  contentPadding: const EdgeInsetsDirectional.only(
                      start: _folderOptionIndent),
                  title: Text(translate('Change Path'),
                      style: const TextStyle(fontSize: 20)),
                  trailing: const Icon(Icons.chevron_right),
                  enabled: !permissionChangeLocked,
                  onTap: _selectFolder,
                ),
              hasAudioPermission
                  ? PermissionRow(
                      translate("Audio Capture"),
                      serverModel.audioOk,
                      serverModel.toggleAudio,
                      enabled: !permissionChangeLocked)
                  : Row(children: [
                      Icon(Icons.info_outline).marginOnly(right: 15),
                      Expanded(
                          child: Text(
                        translate("android_version_audio_tip"),
                        style: const TextStyle(
                            fontSize: 18, color: MyTheme.darkGray),
                      ))
                    ]),
              PermissionRow(
                translate("Enable clipboard"),
                serverModel.clipboardOk,
                serverModel.toggleClipboard,
                enabled: !permissionChangeLocked,
              ),
            ],
          ),
        ]));'''

DART_REFUSER_ACCEPTER = r'''    return Row(mainAxisAlignment: MainAxisAlignment.end, children: [
      SizedBox(
              height: 64,
              child: OutlinedButton(
                  child: Text(translate('cdip_refuse'),
                      style: const TextStyle(fontSize: 22)),
                  onPressed: () {
                    serverModel.sendLoginResponse(client, false);
                  }))
          .marginOnly(right: 15),
      if (serverModel.approveMode != 'password')
        SizedBox(
            height: 64,
            child: ElevatedButton.icon(
                style: ButtonStyle(
                    backgroundColor: MaterialStateProperty.all(Colors.green)),
                icon: const Icon(Icons.check, size: 32),
                label: Text(translate('cdip_accept'),
                    style: const TextStyle(
                        fontSize: 22, fontWeight: FontWeight.bold)),
                onPressed: () {
                  serverModel.sendLoginResponse(client, true);
                })),
    ]);
  }

'''

DART_PAGE_SANS_DEFILEMENT = r'''    return ChangeNotifierProvider.value(
        value: gFFI.serverModel,
        child: Consumer<ServerModel>(builder: (context, serverModel, child) {
          // en paysage, avec un aidant connecté ou une demande : demande et autorisations côte à côte
          final cotesACote =
              MediaQuery.of(context).orientation == Orientation.landscape &&
                  serverModel.clients.isNotEmpty;
          return LayoutBuilder(
              builder: (context, contraintes) => SingleChildScrollView(
                    controller: gFFI.serverModel.controller,
                    child: SizedBox(
                      width: contraintes.maxWidth,
                      height: contraintes.maxHeight,
                      // filet de sécurité : le contenu est réduit pour tenir, jamais coupé
                      child: FittedBox(
                        fit: BoxFit.scaleDown,
                        alignment: Alignment.topCenter,
                        child: SizedBox(
                          width: contraintes.maxWidth,
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              buildPresetPasswordWarningMobile(),
                              gFFI.serverModel.isStart
                                  ? ServerInfo()
                                  : ServiceNotRunningNotification(),
                              if (cotesACote)
                                const Row(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Expanded(child: ConnectionManager()),
                                      Expanded(child: PermissionChecker()),
                                    ])
                              else ...[
                                const ConnectionManager(),
                                const PermissionChecker(),
                              ],
                              SizedBox.fromSize(size: const Size(0, 8.0)),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ));
        }));
'''


def corriger_interface(racine: pathlib.Path) -> None:
    """Interface simple pour personnes âgées : gros boutons, bouton « Accueil » en haut à droite, aucun texte trop petit.

    - home_page.dart : barre du haut plus haute, avec un gros bouton « Accueil » à droite (il ferme l'application et
      ramène à l'écran précédent) ; libellés de la barre du bas agrandis ;
    - server_page.dart : état du partage en grand, identifiant en grand, un très gros bouton « Démarrer le partage » /
      « Arrêter le partage », deux autorisations seulement en évidence (les autres sont dans « Autres autorisations »),
      boutons « Accepter » / « Refuser » d'une demande de connexion en grand, plus de menu de réglages de sécurité,
      plus de mot de passe affiché."""
    accueil = racine / "flutter/lib/mobile/pages/home_page.dart"
    s = lire(accueil)
    assert "SystemNavigator" not in s, "interface déjà modifiée (home_page.dart)"
    s = remplacer_exactement(s, "import 'package:flutter/material.dart';\n",
                             "import 'package:flutter/material.dart';\n"
                             "import 'package:flutter/services.dart' show SystemNavigator;\n",
                             "import de SystemNavigator (home_page.dart)")
    s = remplacer_exactement(
        s,
        "          appBar: AppBar(\n"
        "            centerTitle: true,\n"
        "            title: appTitle(),\n"
        "            actions: _pages.elementAt(_selectedIndex).appBarActions,\n",
        "          appBar: AppBar(\n"
        "            toolbarHeight: 76,\n"
        "            automaticallyImplyLeading: false,\n"
        "            centerTitle: true,\n"
        "            title: appTitle(),\n"
        "            actions: [\n"
        "              Padding(\n"
        "                padding: const EdgeInsets.fromLTRB(0, 8, 10, 8),\n"
        "                child: ElevatedButton.icon(\n"
        "                  style: ElevatedButton.styleFrom(\n"
        "                      backgroundColor: Colors.white,\n"
        "                      foregroundColor: MyTheme.accent),\n"
        "                  icon: const Icon(Icons.home, size: 32),\n"
        "                  label: Text(translate('cdip_home'),\n"
        "                      style: const TextStyle(\n"
        "                          fontSize: 22, fontWeight: FontWeight.bold)),\n"
        "                  onPressed: () {\n"
        "                    SystemNavigator.pop();\n"
        "                  },\n"
        "                ),\n"
        "              ),\n"
        "              ..._pages.elementAt(_selectedIndex).appBarActions,\n"
        "            ],\n",
        "barre du haut avec le bouton Accueil à droite (home_page.dart)")
    s = remplacer_exactement(
        s,
        "            type: BottomNavigationBarType.fixed,\n",
        "            type: BottomNavigationBarType.fixed,\n"
        "            selectedFontSize: 20,\n"
        "            unselectedFontSize: 18,\n"
        "            iconSize: 36,\n",
        "barre du bas agrandie (home_page.dart)")
    s = remplacer_exactement(
        s,
        "    return Text(bind.mainGetAppNameSync());\n",
        "    return Text(bind.mainGetAppNameSync(),\n"
        "        style: const TextStyle(fontSize: 26, fontWeight: FontWeight.bold));\n",
        "titre agrandi (home_page.dart)")
    ecrire(accueil, s)

    page = racine / "flutter/lib/mobile/pages/server_page.dart"
    s = lire(page)
    assert "Démarrer le partage" not in s, "interface déjà modifiée (server_page.dart)"
    # plus de menu de réglages de sécurité (mode d'acceptation, mots de passe) dans la barre du haut
    s = remplacer_exactement(
        s,
        "  final appBarActions = (!bind.isDisableSettings() &&\n"
        "          bind.mainGetBuildinOption(key: kOptionHideSecuritySetting) != 'Y')\n"
        "      ? [_DropDownAction()]\n"
        "      : [];\n",
        "  final appBarActions = <Widget>[];\n",
        "menu de sécurité retiré (server_page.dart)")
    s = _remplacer_entre(s, "class ServiceNotRunningNotification extends StatelessWidget {",
                         "class ScamWarningDialog extends StatefulWidget {", DART_SERVICE_ARRETE,
                         "service arrêté (server_page.dart)")
    s = _remplacer_entre(s, "class ServerInfo extends StatelessWidget {",
                         "class PermissionChecker extends StatefulWidget {", DART_SERVER_INFO,
                         "informations du service (server_page.dart)")
    s = _remplacer_entre(s, "    return PaddingCard(\n        title: translate(\"Permissions\"),",
                         "\n  }\n}\n\nclass PermissionRow extends StatelessWidget {", DART_AUTORISATIONS,
                         "autorisations (server_page.dart)")
    s = remplacer_exactement(
        s,
        "    return SwitchListTile(\n"
        "        visualDensity: VisualDensity.compact,\n"
        "        contentPadding: EdgeInsets.all(0),\n"
        "        title: Text(name),\n",
        "    return SwitchListTile(\n"
        "        contentPadding: const EdgeInsets.symmetric(vertical: 2),\n"
        "        title: Text(name, style: const TextStyle(fontSize: 22)),\n",
        "interrupteurs agrandis (server_page.dart)")
    # demande de connexion : gros boutons « Refuser » et « Accepter »
    s = _remplacer_entre(s, "    return Row(mainAxisAlignment: MainAxisAlignment.end, children: [\n"
                            "      TextButton(\n          child: Text(translate(\"Dismiss\")),\n"
                            "          onPressed: () {\n            serverModel.sendLoginResponse(client, false);",
                         "  List<Widget> _buildNewVoiceCallHint(", DART_REFUSER_ACCEPTER,
                         "boutons de la demande de connexion (server_page.dart)")
    s = remplacer_exactement(
        s,
        "      icon: const Icon(Icons.close),\n"
        "      onPressed: () {\n"
        "        bind.cmCloseConnection(connId: client.id);\n",
        "      icon: const Icon(Icons.close, size: 32),\n"
        "      onPressed: () {\n"
        "        bind.cmCloseConnection(connId: client.id);\n",
        "bouton Déconnecter (server_page.dart)")
    s = remplacer_exactement(
        s,
        "      label: Text(translate(\"Disconnect\")),\n",
        "      label: Text(translate(\"Disconnect\"), style: const TextStyle(fontSize: 22)),\n",
        "libellé Déconnecter (server_page.dart)")
    s = remplacer_exactement(
        s,
        "                          translate(\"android_new_connection_tip\"),\n"
        "                          style: Theme.of(context).textTheme.bodyMedium,\n",
        "                          translate(\"android_new_connection_tip\"),\n"
        "                          style: const TextStyle(fontSize: 20),\n",
        "texte de la demande (server_page.dart)")
    s = remplacer_exactement(
        s,
        "                    Text(client.name, style: const TextStyle(fontSize: 18)),\n"
        "                    const SizedBox(width: 8),\n"
        "                    Text(client.peerId, style: const TextStyle(fontSize: 10))\n",
        "                    Text(client.name, style: const TextStyle(fontSize: 24)),\n"
        "                    const SizedBox(width: 8),\n"
        "                    Text(client.peerId, style: const TextStyle(fontSize: 18))\n",
        "nom et identifiant du demandeur (server_page.dart)")
    ecrire(page, s)


def corriger_arret_automatique(racine: pathlib.Path) -> None:
    """Arrêt automatique du partage 3 minutes après la fin d'une prise de contrôle.

    Une fois l'aidant déconnecté, le service de partage reste actif sans rien diffuser, avec sa petite icône flottante
    au bord de l'écran. Le minuteur existant de ServerModel (toutes les 500 ms) surveille maintenant les clients : dès
    qu'une session a eu lieu puis qu'aucun client n'est plus connecté, un compte à rebours de 3 minutes démarre ; une
    nouvelle connexion l'annule. À son terme, le service est arrêté (stopService détruit MainService, qui retire
    l'icône flottante) puis l'application se ferme. Sans session préalable, aucun minuteur : la personne a le temps
    d'appeler son aidant après avoir démarré le partage."""
    modele = racine / "flutter/lib/models/server_model.dart"
    s = lire(modele)
    assert "surveillerInactivite" not in s, "arrêt automatique déjà appliqué (server_model.dart)"
    s = remplacer_exactement(
        s,
        "import 'package:flutter/material.dart';\n",
        "import 'package:flutter/material.dart';\n"
        "import 'package:flutter/services.dart' show SystemNavigator;\n",
        "import de SystemNavigator (server_model.dart)")
    s = remplacer_exactement(
        s,
        "      updatePasswordModel();\n"
        "    }\n"
        "\n"
        "    if (!isTest) {\n",
        "      updatePasswordModel();\n"
        "      surveillerInactivite();\n"
        "    }\n"
        "\n"
        "    if (!isTest) {\n",
        "appel de la surveillance dans le minuteur (server_model.dart)")
    s = remplacer_exactement(
        s,
        "  /// Stop the screen sharing service.\n",
        """  // Assistance CDIP : arret automatique 3 minutes apres la fin d'une prise de controle
  static const int _delaiArretApresSessionSecondes = 180;
  bool _sessionVue = false;
  DateTime? _sansConnexionDepuis;
  bool _arretApresSessionEnCours = false;

  void surveillerInactivite() {
    if (!isAndroid) return;
    if (!_isStart) {
      _sessionVue = false;
      _sansConnexionDepuis = null;
      return;
    }
    if (_arretApresSessionEnCours) return;
    if (_clients.any((c) => !c.disconnected)) {
      _sessionVue = true;
      _sansConnexionDepuis = null;
      return;
    }
    if (!_sessionVue) return;
    _sansConnexionDepuis ??= DateTime.now();
    if (DateTime.now().difference(_sansConnexionDepuis!).inSeconds >=
        _delaiArretApresSessionSecondes) {
      arreterApresSession();
    }
  }

  Future<void> arreterApresSession() async {
    _arretApresSessionEnCours = true;
    try {
      await stopService();
    } finally {
      _sessionVue = false;
      _sansConnexionDepuis = null;
      _arretApresSessionEnCours = false;
    }
    SystemNavigator.pop();
  }

  /// Stop the screen sharing service.
""",
        "arrêt automatique après la session (server_model.dart)")
    ecrire(modele, s)


def corriger_finitions(racine: pathlib.Path) -> None:
    """Finitions de l'interface pour personnes âgées.

    - settings_page.dart : la page « Paramètres » ne garde que la langue, le thème et « À propos ». Proxy, « Déployer »,
      WebSocket, repli TLS, UDP, « hole punching » (TCP, UDP, IPv6), WebRTC, codec matériel, enregistrement et réglages
      d'affichage par défaut n'ont pas à être modifiables par la personne aidée (un mauvais réglage couperait
      l'assistance) ;
    - server_model.dart : la fenêtre « Acceptez-vous ? » d'une demande de connexion reprend les gros boutons « Refuser »
      et « Accepter » et des textes agrandis ; la croix de fermeture, qui laissait la demande sans réponse, disparaît."""
    reglages = racine / "flutter/lib/mobile/pages/settings_page.dart"
    s = lire(reglages)
    assert "Assistance CDIP : page epuree" not in s, "finitions déjà appliquées (settings_page.dart)"
    s = remplacer_exactement(
        s,
        "    final incomingOnly = bind.isIncomingOnly();\n",
        "    // Assistance CDIP : page epuree (langue, theme, a propos)\n"
        "    final incomingOnly = true;\n",
        "réglages de connexion sortante masqués (settings_page.dart)")
    s = remplacer_exactement(
        s, "          if (!_hideNetwork && !_hideProxy)\n", "          if (false)\n",
        "proxy masqué (settings_page.dart)")
    s = remplacer_exactement(
        s,
        "          if (isAndroid && !bind.isOutgoingOnly())\n"
        "            SettingsTile(\n"
        "                title: Text(translate('Deploy')),\n",
        "          if (false)\n"
        "            SettingsTile(\n"
        "                title: Text(translate('Deploy')),\n",
        "« Déployer » masqué (settings_page.dart)")
    s = remplacer_exactement(
        s,
        "          if (!_isUsingPublicServer)\n"
        "            SettingsTile.switchTile(\n"
        "              title: Text(translate('Allow insecure TLS fallback')),\n",
        "          if (false)\n"
        "            SettingsTile.switchTile(\n"
        "              title: Text(translate('Allow insecure TLS fallback')),\n",
        "repli TLS masqué (settings_page.dart)")
    s = remplacer_exactement(
        s, "          if (isAndroid && !outgoingOnly && !_isUsingPublicServer)\n", "          if (false)\n",
        "UDP masqué (settings_page.dart)")
    s = remplacer_exactement(
        s,
        "        if (isAndroid)\n"
        "          SettingsSection(title: Text(translate('Hardware Codec')), tiles: [\n",
        "        if (false)\n"
        "          SettingsSection(title: Text(translate('Hardware Codec')), tiles: [\n",
        "codec matériel masqué (settings_page.dart)")
    s = remplacer_exactement(
        s,
        "        if (isAndroid)\n"
        "          SettingsSection(\n"
        "            title: Text(translate(\"Recording\")),\n",
        "        if (false)\n"
        "          SettingsSection(\n"
        "            title: Text(translate(\"Recording\")),\n",
        "enregistrement masqué (settings_page.dart)")
    s = remplacer_exactement(
        s, "        if (!bind.isIncomingOnly()) defaultDisplaySection(),\n", "        if (false) defaultDisplaySection(),\n",
        "affichage par défaut masqué (settings_page.dart)")
    ecrire(reglages, s)

    modele = racine / "flutter/lib/models/server_model.dart"
    s = lire(modele)
    s = remplacer_exactement(
        s,
        "        title:\n"
        "            Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [\n"
        "          Text(translate(title)),\n"
        "          IconButton(onPressed: close, icon: const Icon(Icons.close))\n"
        "        ]),\n"
        "        content: Column(\n"
        "          mainAxisSize: MainAxisSize.min,\n"
        "          mainAxisAlignment: MainAxisAlignment.center,\n"
        "          crossAxisAlignment: CrossAxisAlignment.start,\n"
        "          children: [\n"
        "            Text(translate(contentTitle)),\n"
        "            ClientInfo(client),\n"
        "            Text(\n"
        "              translate(content),\n"
        "              style: Theme.of(globalKey.currentContext!).textTheme.bodyMedium,\n"
        "            ),\n"
        "          ],\n"
        "        ),\n"
        "        actions: [\n"
        "          dialogButton(\"Dismiss\", onPressed: cancel, isOutline: true),\n"
        "          if (approveMode != 'password')\n"
        "            dialogButton(\"Accept\", onPressed: submit),\n"
        "        ],\n",
        "        title: Text(translate(title),\n"
        "            style: const TextStyle(fontSize: 26, fontWeight: FontWeight.bold)),\n"
        "        content: Column(\n"
        "          mainAxisSize: MainAxisSize.min,\n"
        "          mainAxisAlignment: MainAxisAlignment.center,\n"
        "          crossAxisAlignment: CrossAxisAlignment.start,\n"
        "          children: [\n"
        "            Text(translate(contentTitle),\n"
        "                style: const TextStyle(\n"
        "                    fontSize: 24, fontWeight: FontWeight.bold)),\n"
        "            ClientInfo(client),\n"
        "            Text(\n"
        "              translate(content),\n"
        "              style: const TextStyle(fontSize: 20),\n"
        "            ),\n"
        "          ],\n"
        "        ),\n"
        "        actions: [\n"
        "          SizedBox(\n"
        "              height: 72,\n"
        "              child: OutlinedButton(\n"
        "                  onPressed: cancel,\n"
        "                  child: Text(translate('cdip_refuse'),\n"
        "                      style: const TextStyle(fontSize: 24)))),\n"
        "          if (approveMode != 'password')\n"
        "            SizedBox(\n"
        "                height: 72,\n"
        "                child: ElevatedButton.icon(\n"
        "                    style: ButtonStyle(\n"
        "                        backgroundColor:\n"
        "                            MaterialStateProperty.all(Colors.green)),\n"
        "                    icon: const Icon(Icons.check, size: 32),\n"
        "                    label: Text(translate('cdip_accept'),\n"
        "                        style: const TextStyle(\n"
        "                            fontSize: 24, fontWeight: FontWeight.bold)),\n"
        "                    onPressed: submit)),\n"
        "        ],\n",
        "fenêtre d'acceptation à gros boutons (server_model.dart)")
    ecrire(modele, s)


def corriger_ouverture_sur_demande(racine: pathlib.Path) -> None:
    """Ouvre l'application en plein écran à chaque demande de prise de contrôle.

    Quand l'application est en arrière-plan (cas habituel : Facilotab est au premier plan), une demande de prise de
    contrôle ne produisait qu'une petite notification en haut de l'écran : la personne devait deviner qu'il fallait la
    toucher pour voir la fenêtre « Acceptez-vous ? ». Le service (MainService) ramène maintenant l'activité principale
    au premier plan dès qu'il poste cette notification. Une application peut démarrer une activité depuis l'arrière-plan
    quand l'autorisation « Afficher par-dessus les autres applications » est accordée, ce qui est le cas : c'est elle
    qui affiche l'icône flottante de bordure. La notification reste en secours si Android refuse le démarrage."""
    service = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/MainService.kt"
    s = lire(service)
    assert "ouvrirSurDemande" not in s, "ouverture sur demande déjà appliquée (MainService.kt)"
    s = remplacer_exactement(
        s,
        "            .build()\n"
        "        notificationManager.notify(getClientNotifyID(clientID), notification)\n"
        "    }\n"
        "\n"
        "    private fun onClientAuthorizedNotification(\n",
        "            .build()\n"
        "        notificationManager.notify(getClientNotifyID(clientID), notification)\n"
        "        ouvrirSurDemande()\n"
        "    }\n"
        "\n"
        "    // Assistance CDIP : la fenetre d'acceptation s'affiche en plein ecran, sans attendre un toucher sur la notification\n"
        "    private fun ouvrirSurDemande() {\n"
        "        try {\n"
        "            val intent = Intent(this, MainActivity::class.java).apply {\n"
        "                flags = Intent.FLAG_ACTIVITY_NEW_TASK or\n"
        "                        Intent.FLAG_ACTIVITY_REORDER_TO_FRONT or\n"
        "                        Intent.FLAG_ACTIVITY_SINGLE_TOP\n"
        "            }\n"
        "            startActivity(intent)\n"
        "        } catch (e: Exception) {\n"
        "            Log.e(logTag, \"ouverture de l'application sur demande impossible\", e)\n"
        "        }\n"
        "    }\n"
        "\n"
        "    private fun onClientAuthorizedNotification(\n",
        "ouverture de l'application sur demande (MainService.kt)")
    ecrire(service, s)


def corriger_retour_apres_autorisation(racine: pathlib.Path) -> None:
    """Ramène l'application au premier plan dès qu'une autorisation demandée dans les réglages d'Android est accordée.

    Pour « Afficher par-dessus les autres applications » et pour la saisie à distance (service d'accessibilité), Android
    ouvre ses réglages et la personne doit ensuite revenir elle-même, en général en touchant « Retour » deux ou trois
    fois. Dès l'ouverture des réglages, l'application surveille maintenant l'autorisation (toutes les 0,4 s, pendant
    2 minutes) et se remet au premier plan toute seule quand elle est accordée. Les deux autorisations passent par
    requestPermission et startAction (common.kt) : un seul endroit à corriger."""
    commun = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/common.kt"
    s = lire(commun)
    assert "revenirQuandAutorise" not in s, "retour après autorisation déjà appliqué (common.kt)"
    s = remplacer_exactement(
        s,
        "fun requestPermission(context: Context, type: String) {\n"
        "    XXPermissions.with(context)\n",
        "fun requestPermission(context: Context, type: String) {\n"
        "    // Assistance CDIP : retour automatique a l'application quand l'affichage par-dessus les autres est accorde\n"
        "    if (type == \"android.permission.SYSTEM_ALERT_WINDOW\") {\n"
        "        val app = context.applicationContext\n"
        "        revenirQuandAutorise(app) { Settings.canDrawOverlays(app) }\n"
        "    }\n"
        "    XXPermissions.with(context)\n",
        "retour après autorisation de superposition (common.kt)")
    s = remplacer_exactement(
        s,
        "fun startAction(context: Context, action: String) {\n"
        "    try {\n",
        "fun startAction(context: Context, action: String) {\n"
        "    // Assistance CDIP : retour automatique a l'application quand la saisie a distance (accessibilite) est activee\n"
        "    if (ACTION_ACCESSIBILITY_SETTINGS == action) {\n"
        "        revenirQuandAutorise(context.applicationContext) { InputService.isOpen }\n"
        "    }\n"
        "    try {\n",
        "retour après autorisation de saisie (common.kt)")
    s = remplacer_exactement(
        s,
        "class AudioReader(val bufSize: Int, private val maxFrames: Int) {\n",
        "// Assistance CDIP : surveille une autorisation demandee dans les reglages d'Android ; des qu'elle est accordee,\n"
        "// l'application revient d'elle-meme au premier plan (la personne n'a plus a toucher Retour plusieurs fois).\n"
        "// Une seule surveillance a la fois ; abandon au bout de 2 minutes.\n"
        "private var surveillanceAutorisation = 0\n"
        "\n"
        "fun revenirQuandAutorise(app: Context, accordee: () -> Boolean) {\n"
        "    if (accordee()) return\n"
        "    val numero = ++surveillanceAutorisation\n"
        "    val fin = java.lang.System.currentTimeMillis() + 120000L\n"
        "    val handler = Handler(Looper.getMainLooper())\n"
        "    handler.postDelayed(object : Runnable {\n"
        "        override fun run() {\n"
        "            if (numero != surveillanceAutorisation) return\n"
        "            if (accordee()) {\n"
        "                try {\n"
        "                    app.startActivity(Intent(app, MainActivity::class.java).apply {\n"
        "                        flags = Intent.FLAG_ACTIVITY_NEW_TASK or\n"
        "                                Intent.FLAG_ACTIVITY_REORDER_TO_FRONT or\n"
        "                                Intent.FLAG_ACTIVITY_SINGLE_TOP\n"
        "                    })\n"
        "                } catch (e: Exception) {\n"
        "                    Log.e(\"AssistanceCDIP\", \"retour a l'application impossible\", e)\n"
        "                }\n"
        "            } else if (java.lang.System.currentTimeMillis() < fin) {\n"
        "                handler.postDelayed(this, 400L)\n"
        "            }\n"
        "        }\n"
        "    }, 1000L)\n"
        "}\n"
        "\n"
        "class AudioReader(val bufSize: Int, private val maxFrames: Int) {\n",
        "surveillance des autorisations (common.kt)")
    ecrire(commun, s)


def corriger_page_sans_defilement(racine: pathlib.Path) -> None:
    """Page de partage d'écran tenant entièrement à l'écran, sans défilement, et un seul bouton d'arrêt.

    Avec la police système à 2,0 en paysage, la zone utile ne fait qu'environ 490 pixels de haut : la carte « Votre
    appareil », la demande de contrôle et les autorisations, empilées, débordaient et les boutons « Accepter » ou
    « Arrêter » étaient coupés. Maintenant :
    - un seul bouton rouge pendant une prise de contrôle, « Arrêter le partage » : il ferme d'abord toutes les connexions
      (ServerModel.stopService appelle closeAll, même appel que « Déconnecter ») puis arrête le service ; le bouton
      « Déconnecter » est retiré ;
    - en paysage, quand un aidant est connecté ou demande la main, la demande (ou la prise de contrôle en cours) et les
      autorisations sont côte à côte sous l'état et l'identifiant ; les titres de cartes sont retirés (la place est comptée) ;
    - le titre de la carte du demandeur dit ce qui se passe (« Demande de prise de contrôle », « Prise de contrôle en
      cours ») ;
    - filet de sécurité : si malgré tout le contenu dépasse (police encore plus grande, petit écran), il est réduit pour
      tenir dans la zone au lieu d'être coupé ou de défiler."""
    page = racine / "flutter/lib/mobile/pages/server_page.dart"
    s = lire(page)
    assert "Assistance CDIP : un seul bouton" not in s, "page sans défilement déjà appliquée (server_page.dart)"
    s = remplacer_exactement(
        s,
        "                  client.authorized\n"
        "                      ? _buildDisconnectButton(client)\n"
        "                      : _buildNewConnectionHint(serverModel, client),\n",
        "                  // Assistance CDIP : un seul bouton d'arret (« Arreter le partage », carte Autorisations)\n"
        "                  client.authorized\n"
        "                      ? const SizedBox.shrink()\n"
        "                      : _buildNewConnectionHint(serverModel, client),\n",
        "bouton « Déconnecter » retiré (server_page.dart)")
    s = remplacer_exactement(
        s,
        "                title: translate(\n"
        "                    client.isFileTransfer ? \"Transfer file\" : \"Share screen\"),\n",
        "                title: client.isFileTransfer\n"
        "                    ? translate(\"Transfer file\")\n"
        "                    : (client.authorized\n"
        "                        ? translate('cdip_control_in_progress')\n"
        "                        : translate('cdip_control_request')),\n",
        "titre de la carte du demandeur (server_page.dart)")
    s = remplacer_exactement(
        s,
        "            padding:\n"
        "                const EdgeInsets.symmetric(vertical: 15.0, horizontal: 20.0),\n",
        "            padding:\n"
        "                const EdgeInsets.symmetric(vertical: 10.0, horizontal: 20.0),\n",
        "cartes moins hautes (server_page.dart)")
    s = _remplacer_entre(s, "    return ChangeNotifierProvider.value(\n"
                            "        value: gFFI.serverModel,\n"
                            "        child: Consumer<ServerModel>(\n"
                            "            builder: (context, serverModel, child) => SingleChildScrollView(",
                         "  }\n}\n\nvoid checkService() async {", DART_PAGE_SANS_DEFILEMENT,
                         "page sans défilement (server_page.dart)")
    ecrire(page, s)


def corriger_ecran_noir(racine: pathlib.Path) -> None:
    """Plus d'écran noir quand la fenêtre « Démarrer l'enregistrement ou la diffusion ? » d'Android n'a pas été acceptée.

    Constaté le 09/12/2026 sur la Tab 60 (journal Android) : la demande de prise de contrôle d'un aidant est arrivée une
    seconde après l'ouverture de cette fenêtre. L'ouverture sur demande (étape 19) a remis l'application au premier plan :
    la fenêtre d'Android est passée derrière, n'a jamais été acceptée, et l'aidant, une fois accepté, ne recevait aucune
    image (« startCapture fail, mediaProjection is null »). Rien ne le signalait, ni sur la tablette ni chez l'aidant.
    Maintenant :
    - tant que cette fenêtre d'Android est ouverte, l'application ne se remet jamais d'elle-même au premier plan
      (ouverture sur demande, retour après autorisation) : la fenêtre reste devant la personne ;
    - si un aidant est accepté alors que la capture n'est pas autorisée, la fenêtre d'Android est redemandée aussitôt ;
      dès que la personne touche « Démarrer », l'image part vers l'aidant sans autre manipulation ;
    - la tablette n'affiche plus « Prêt » quand son écran n'est pas partagé, mais « Votre écran n'est pas encore
      partagé »."""
    android = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb"

    # 1. fenêtre de capture d'Android ouverte : repère commun (common.kt, après l'étape 20)
    commun = android / "common.kt"
    s = lire(commun)
    assert "demandeCaptureEnCours" not in s, "correction de l'écran noir déjà appliquée (common.kt)"
    s = remplacer_exactement(
        s,
        "private var surveillanceAutorisation = 0\n",
        "private var surveillanceAutorisation = 0\n"
        "\n"
        "// Assistance CDIP : heure d'ouverture de la fenetre de capture d'ecran d'Android (0 = fermee). Tant qu'elle est\n"
        "// ouverte, l'application ne doit pas se remettre au premier plan : la fenetre passerait derriere et ne serait\n"
        "// jamais acceptee. Au-dela de 2 minutes, le repere est ignore (fenetre fermee sans retour).\n"
        "@Volatile\n"
        "var demandeCaptureDepuis = 0L\n"
        "\n"
        "fun demandeCaptureEnCours(): Boolean {\n"
        "    val depuis = demandeCaptureDepuis\n"
        "    return depuis != 0L && java.lang.System.currentTimeMillis() - depuis < 120000L\n"
        "}\n",
        "repère de la fenêtre de capture (common.kt)")
    s = remplacer_exactement(
        s,
        "            if (accordee()) {\n"
        "                try {\n"
        "                    app.startActivity(",
        "            if (accordee()) {\n"
        "                // fenetre de capture d'Android ouverte : ne pas la recouvrir\n"
        "                if (demandeCaptureEnCours()) return\n"
        "                try {\n"
        "                    app.startActivity(",
        "retour après autorisation sans recouvrir la fenêtre de capture (common.kt)")
    ecrire(commun, s)

    # 2. la fenêtre transparente qui ouvre celle d'Android pose et retire le repère
    transparente = android / "PermissionRequestTransparentActivity.kt"
    s = lire(transparente)
    s = remplacer_exactement(
        s,
        "            ACT_REQUEST_MEDIA_PROJECTION -> {\n",
        "            ACT_REQUEST_MEDIA_PROJECTION -> {\n"
        "                demandeCaptureDepuis = java.lang.System.currentTimeMillis()\n",
        "repère posé à l'ouverture de la fenêtre de capture (PermissionRequestTransparentActivity.kt)")
    s = remplacer_exactement(
        s,
        "    private fun launchService(mediaProjectionResultIntent: Intent) {\n",
        "    override fun onDestroy() {\n"
        "        demandeCaptureDepuis = 0L\n"
        "        super.onDestroy()\n"
        "    }\n"
        "\n"
        "    private fun launchService(mediaProjectionResultIntent: Intent) {\n",
        "repère retiré à la fermeture (PermissionRequestTransparentActivity.kt)")
    ecrire(transparente, s)

    # 3. service : pas d'ouverture sur demande par-dessus la fenêtre de capture ; capture non autorisée au moment où un
    #    aidant est accepté -> la fenêtre d'Android est redemandée, la capture démarre dès qu'elle est acceptée
    service = android / "MainService.kt"
    s = lire(service)
    s = remplacer_exactement(
        s,
        "    private fun ouvrirSurDemande() {\n"
        "        try {\n",
        "    private fun ouvrirSurDemande() {\n"
        "        // fenetre de capture d'Android ouverte : ne pas la recouvrir (la notification reste)\n"
        "        if (demandeCaptureEnCours()) return\n"
        "        try {\n",
        "ouverture sur demande sans recouvrir la fenêtre de capture (MainService.kt)")
    s = remplacer_exactement(
        s,
        "        if (mediaProjection == null) {\n"
        "            Log.w(logTag, \"startCapture fail,mediaProjection is null\")\n"
        "            return false\n"
        "        }\n",
        "        if (mediaProjection == null) {\n"
        "            Log.w(logTag, \"startCapture fail,mediaProjection is null\")\n"
        "            // Assistance CDIP : redemander la fenetre de capture d'Android ; replaceMediaProjection demarre la\n"
        "            // capture des qu'elle est acceptee (captureRestartPending)\n"
        "            captureRestartPending = true\n"
        "            captureRestartInVoiceCall = inVoiceCall\n"
        "            if (!demandeCaptureEnCours()) {\n"
        "                Log.d(logTag, \"capture non autorisee : nouvelle demande a Android\")\n"
        "                requestMediaProjection()\n"
        "            }\n"
        "            return false\n"
        "        }\n",
        "nouvelle demande de capture quand un aidant est accepté (MainService.kt)")
    ecrire(service, s)

    # 4. état affiché : « Prêt » seulement si l'écran est réellement partagé
    page = racine / "flutter/lib/mobile/pages/server_page.dart"
    s = lire(page)
    s = remplacer_exactement(
        s,
        "      } else {\n"
        "        return Row(children: [\n"
        "          const Icon(Icons.check_circle, color: colorPositive, size: iconSize)\n",
        "      } else if (!serverModel.mediaOk) {\n"
        "        // Assistance CDIP : connecte au serveur, mais la capture d'ecran n'est pas autorisee (fenetre d'Android\n"
        "        // annulee, fermee par un toucher a cote, ou autorisation expiree) : gros bouton pour la redemander\n"
        "        return Column(\n"
        "            crossAxisAlignment: CrossAxisAlignment.start,\n"
        "            mainAxisSize: MainAxisSize.min,\n"
        "            children: [\n"
        "              Row(children: [\n"
        "                const Icon(Icons.warning_amber_sharp,\n"
        "                        color: Colors.orange, size: iconSize)\n"
        "                    .marginOnly(right: 15),\n"
        "                Expanded(\n"
        "                    child: Text(translate('cdip_screen_not_shared'),\n"
        "                        style: textStyleStatus))\n"
        "              ]),\n"
        "              const SizedBox(height: 12),\n"
        "              SizedBox(\n"
        "                  width: double.infinity,\n"
        "                  height: 64,\n"
        "                  child: ElevatedButton.icon(\n"
        "                      style: ButtonStyle(\n"
        "                          backgroundColor:\n"
        "                              MaterialStateProperty.all(Colors.orange)),\n"
        "                      icon: const Icon(Icons.screen_share, size: 32),\n"
        "                      onPressed: serverModel.toggleService,\n"
        "                      label: Text(translate('cdip_show_my_screen'),\n"
        "                          style: const TextStyle(\n"
        "                              fontSize: 22, fontWeight: FontWeight.bold)))),\n"
        "            ]);\n"
        "      } else {\n"
        "        return Row(children: [\n"
        "          const Icon(Icons.check_circle, color: colorPositive, size: iconSize)\n",
        "état « écran pas encore partagé » (server_page.dart)")
    ecrire(page, s)

    # 5. service démarré mais capture non autorisée : « Voir mon écran » et le gros bouton redemandent la fenêtre
    #    d'Android (au lieu de proposer d'arrêter le service)
    modele = racine / "flutter/lib/models/server_model.dart"
    s = lire(modele)
    s = remplacer_exactement(
        s,
        "  toggleService() async {\n"
        "    if (_isStart) {\n",
        "  toggleService() async {\n"
        "    // Assistance CDIP : service demarre mais capture non autorisee -> redemander la fenetre d'Android\n"
        "    if (isAndroid && _isStart && !_mediaOk) {\n"
        "      await parent.target?.invokeMethod(\"init_service\");\n"
        "      return;\n"
        "    }\n"
        "    if (_isStart) {\n",
        "nouvelle demande de capture depuis l'application (server_model.dart)")
    ecrire(modele, s)


def corriger_accueil_et_arret(racine: pathlib.Path) -> None:
    """Bouton « Accueil » qui ramène vraiment à l'accueil, et « Arrêter le service » de l'icône flottante qui marche toujours.

    Remarques de Morgan (Mantis #42897, 10/12/2026) :
    - le bouton « Accueil » fermait l'application (SystemNavigator.pop) : Android revenait à l'application ouverte juste
      avant, par exemple les réglages d'autorisation d'Android. Maintenant il ouvre l'écran d'accueil de la tablette
      (celui qu'Android y a installé, en général Facilotab) ; l'application reste derrière, prête, sans être fermée ;
    - « Arrêter le service » du menu de l'icône flottante ne faisait rien pendant une prise de contrôle : l'ordre passait
      par l'interface de l'application, qui n'existe plus une fois celle-ci fermée (bouton « Accueil », application
      balayée). Maintenant, si l'interface est fermée, le service est arrêté directement : capture d'écran arrêtée,
      notification et icône retirées, puis l'application se termine, ce qui coupe la connexion de l'aidant. Si
      l'interface est ouverte, l'arrêt passe comme avant par l'application (« Arrêter le partage »)."""
    android = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb"

    # 1. commun : nom de l'ordre d'arrêt direct et état de l'interface
    commun = android / "common.kt"
    s = lire(commun)
    assert "ACT_CDIP_ARRET_SERVICE" not in s, "arrêt direct déjà ajouté (common.kt)"
    s = remplacer_exactement(
        s,
        "const val ACT_LOGIN_REQ_NOTIFY = \"LOGIN_REQ_NOTIFY\"\n",
        "const val ACT_LOGIN_REQ_NOTIFY = \"LOGIN_REQ_NOTIFY\"\n"
        "// Assistance CDIP : arret du service demande par l'icone flottante quand l'interface est fermee\n"
        "const val ACT_CDIP_ARRET_SERVICE = \"CDIP_ARRET_SERVICE\"\n"
        "// Assistance CDIP : vrai tant que l'interface (MainActivity et son moteur Flutter) existe\n"
        "@Volatile\n"
        "var interfaceOuverte = false\n",
        "ordre d'arrêt direct (common.kt)")
    ecrire(commun, s)

    # 2. activité : état de l'interface, et ouverture de l'écran d'accueil de la tablette
    activite = android / "MainActivity.kt"
    s = lire(activite)
    s = remplacer_exactement(
        s,
        "        initFlutterChannel(flutterMethodChannel!!)\n",
        "        initFlutterChannel(flutterMethodChannel!!)\n"
        "        interfaceOuverte = true\n",
        "interface ouverte (MainActivity.kt)")
    s = remplacer_exactement(
        s,
        "        Log.e(logTag, \"onDestroy\")\n",
        "        Log.e(logTag, \"onDestroy\")\n"
        "        if (isFinishing) {\n"
        "            interfaceOuverte = false\n"
        "        }\n",
        "interface fermée (MainActivity.kt)")
    s = remplacer_exactement(
        s,
        "                \"stop_service\" -> {\n",
        "                \"cdip_accueil\" -> {\n"
        "                    // Assistance CDIP : ecran d'accueil de la tablette (Facilotab en general), pas l'appli precedente\n"
        "                    try {\n"
        "                        startActivity(Intent(Intent.ACTION_MAIN).apply {\n"
        "                            addCategory(Intent.CATEGORY_HOME)\n"
        "                            flags = Intent.FLAG_ACTIVITY_NEW_TASK\n"
        "                        })\n"
        "                        result.success(true)\n"
        "                    } catch (e: Exception) {\n"
        "                        Log.e(logTag, \"cdip_accueil: $e\")\n"
        "                        result.success(false)\n"
        "                    }\n"
        "                }\n"
        "                \"stop_service\" -> {\n",
        "ouverture de l'écran d'accueil (MainActivity.kt)")
    ecrire(activite, s)

    # 3. icône flottante : arrêt direct si l'interface est fermée
    flottante = android / "FloatingWindowService.kt"
    s = lire(flottante)
    s = remplacer_exactement(
        s,
        "    private fun stopMainService() {\n"
        "        MainActivity.flutterMethodChannel?.invokeMethod(\"stop_service\", null)\n"
        "    }\n",
        "    private fun stopMainService() {\n"
        "        // Assistance CDIP : interface fermee (bouton Accueil, appli balayee) -> arret direct du service\n"
        "        val canal = MainActivity.flutterMethodChannel\n"
        "        if (interfaceOuverte && canal != null) {\n"
        "            canal.invokeMethod(\"stop_service\", null)\n"
        "        } else {\n"
        "            Log.d(logTag, \"Assistance CDIP : interface fermee, arret direct du service\")\n"
        "            startService(Intent(this, MainService::class.java).apply {\n"
        "                action = ACT_CDIP_ARRET_SERVICE\n"
        "            })\n"
        "        }\n"
        "    }\n",
        "arrêt depuis l'icône flottante (FloatingWindowService.kt)")
    ecrire(flottante, s)

    # 4. service : arrêt direct, puis fin de l'application (coupe aussi la connexion de l'aidant)
    service = android / "MainService.kt"
    s = lire(service)
    s = remplacer_exactement(
        s,
        "        super.onStartCommand(intent, flags, startId)\n"
        "        if (intent?.action == ACT_INIT_MEDIA_PROJECTION_AND_SERVICE) {\n",
        "        super.onStartCommand(intent, flags, startId)\n"
        "        if (intent?.action == ACT_CDIP_ARRET_SERVICE) {\n"
        "            // Assistance CDIP : arret demande par l'icone flottante, interface fermee\n"
        "            Log.d(logTag, \"Assistance CDIP : arret direct du service\")\n"
        "            destroy()\n"
        "            Handler(Looper.getMainLooper()).postDelayed({\n"
        "                android.os.Process.killProcess(android.os.Process.myPid())\n"
        "            }, 800)\n"
        "            return START_NOT_STICKY\n"
        "        }\n"
        "        if (intent?.action == ACT_INIT_MEDIA_PROJECTION_AND_SERVICE) {\n",
        "arrêt direct du service (MainService.kt)")
    # application balayée de la liste des applications récentes : l'interface n'existe plus
    s = remplacer_exactement(
        s,
        "        Log.d(logTag, \"onTaskRemoved, closing outgoing sessions\")\n",
        "        Log.d(logTag, \"onTaskRemoved, closing outgoing sessions\")\n"
        "        interfaceOuverte = false\n",
        "interface fermée quand l'application est balayée (MainService.kt)")
    ecrire(service, s)

    # 5. bouton « Accueil » : écran d'accueil de la tablette ; à défaut, fermeture comme avant
    accueil = racine / "flutter/lib/mobile/pages/home_page.dart"
    s = lire(accueil)
    s = remplacer_exactement(
        s,
        "                  onPressed: () {\n"
        "                    SystemNavigator.pop();\n"
        "                  },\n",
        "                  onPressed: () async {\n"
        "                    // Assistance CDIP : ecran d'accueil de la tablette, pas l'application ouverte avant\n"
        "                    bool ok = false;\n"
        "                    try {\n"
        "                      ok = await gFFI.invokeMethod('cdip_accueil');\n"
        "                    } catch (e) {\n"
        "                      ok = false;\n"
        "                    }\n"
        "                    if (!ok) SystemNavigator.pop();\n"
        "                  },\n",
        "bouton Accueil vers l'écran d'accueil de la tablette (home_page.dart)")
    ecrire(accueil, s)


# Textes de l'interface propres à Assistance CDIP : (clé, français, anglais, allemand).
# translate() cherche dans la langue choisie, puis en anglais, puis renvoie la clé : toute autre langue voit l'anglais.
# {nom} est remplacé par le nom de l'application au moment de la compilation.
TRADUCTIONS = [
    ("cdip_service_stopped", "Le partage d’écran est arrêté", "Screen sharing is stopped",
     "Die Bildschirmfreigabe ist beendet"),
    ("cdip_service_stopped_tip", "Appuyez sur le bouton pour permettre à votre aidant de voir votre écran.",
     "Press the button to let your helper see your screen.",
     "Tippen Sie auf die Schaltfläche, damit Ihr Helfer Ihren Bildschirm sehen kann."),
    ("cdip_start_sharing", "Démarrer le partage", "Start sharing", "Freigabe starten"),
    ("cdip_not_ready", "Le service n’est pas prêt : vérifiez la connexion Internet",
     "The service is not ready: check your Internet connection",
     "Der Dienst ist nicht bereit: Prüfen Sie Ihre Internetverbindung"),
    ("cdip_connecting", "Connexion en cours…", "Connecting…", "Verbindung wird hergestellt …"),
    ("cdip_ready", "Prêt : votre aidant peut se connecter", "Ready: your helper can connect",
     "Bereit: Ihr Helfer kann sich verbinden"),
    ("cdip_screen_not_shared", "Votre écran n’est pas encore partagé", "Your screen is not shared yet",
     "Ihr Bildschirm wird noch nicht freigegeben"),
    ("cdip_show_my_screen", "Montrer mon écran à mon aidant", "Show my screen to my helper",
     "Meinem Helfer meinen Bildschirm zeigen"),
    ("cdip_your_id", "Votre identifiant", "Your ID", "Ihre ID"),
    ("cdip_your_device", "Votre appareil", "Your device", "Ihr Gerät"),
    ("cdip_permissions", "Autorisations", "Permissions", "Berechtigungen"),
    ("cdip_stop_sharing", "Arrêter le partage", "Stop sharing", "Freigabe beenden"),
    ("cdip_see_screen", "Voir mon écran", "See my screen", "Meinen Bildschirm anzeigen"),
    ("cdip_allow_helper", "Laisser mon aidant utiliser la tablette", "Let my helper use the tablet",
     "Meinem Helfer die Bedienung des Tablets erlauben"),
    ("cdip_other_permissions", "Autres autorisations", "Other permissions", "Weitere Berechtigungen"),
    ("cdip_refuse", "Refuser", "Decline", "Ablehnen"),
    ("cdip_accept", "Accepter", "Accept", "Annehmen"),
    ("cdip_control_in_progress", "Prise de contrôle en cours", "Remote control in progress",
     "Fernsteuerung läuft"),
    ("cdip_control_request", "Demande de prise de contrôle", "Remote control request",
     "Anfrage zur Fernsteuerung"),
    ("cdip_home", "Accueil", "Home", "Start"),
    ("cdip_legal_notice", MENTION_LEGALE.replace("RustDesk", "{app}"),
     "GNU AGPL v3 licence, no warranty. Based on {app} (© Purslane Ltd.). "
     "Source code: github.com/CDIP-Cergy/AssistanceCDIP",
     "Lizenz GNU AGPL v3, ohne Gewährleistung. Basiert auf {app} (© Purslane Ltd.). "
     "Quellcode: github.com/CDIP-Cergy/AssistanceCDIP"),
    # le service de saisie s'appelle « <nom> (saisie) » dans les réglages d'accessibilité d'Android : le texte qui
    # dit quoi activer doit citer ce libellé, dans chaque langue
    ("android_input_permission_tip2",
     "Veuillez accéder à la page suivante des paramètres système, puis recherchez et accédez à la section "
     "[Services installés] ; activez ensuite le service [{nom} (saisie)].",
     "Please go to the next system settings page, find and enter [Installed Services], then turn on the "
     "[{nom} (input)] service.",
     "Bitte öffnen Sie die nächste Seite der Systemeinstellungen, suchen Sie den Bereich [Installierte Dienste] "
     "und aktivieren Sie dort den Dienst [{nom} (Eingabe)]."),
]

# libellés propres à Android (langue du système) : service de saisie, description du service d'accessibilité.
# Pas de traduction de foreground_service_special_use_subtype : le manifeste la référence (PROPERTY_SPECIAL_USE_FGS_SUBTYPE)
# et le contrôle lintVitalRelease refuse qu'une ressource référencée par le manifeste varie selon la langue.
TEXTES_ANDROID = {
    "": {
        "cdip_service_saisie": "{nom} (input)",
    },
    "fr": {
        "accessibility_service_description": "Permet à d’autres appareils de contrôler votre tablette par des "
                                             "touchers virtuels, lorsque le partage d’écran de {nom} est établi.",
        "cdip_service_saisie": "{nom} (saisie)",
    },
    "de": {
        "accessibility_service_description": "Ermöglicht anderen Geräten, Ihr Tablet per virtuellem Tippen zu "
                                             "steuern, sobald die Bildschirmfreigabe von {nom} aktiv ist.",
        "cdip_service_saisie": "{nom} (Eingabe)",
    },
}


def corriger_traductions(racine: pathlib.Path, nom: str) -> None:
    """Application utilisable en français, en anglais et en allemand.

    Les textes de l'interface ajoutés par les étapes précédentes étaient écrits en français dans le code ; ils passent
    maintenant par translate() de RustDesk avec des clés « cdip_… ». Les tables sont complétées ici :
    - src/lang/fr.rs, en.rs, de.rs : un couple (clé, texte) par texte (voir TRADUCTIONS) ; la langue est celle du
      système, ou celle choisie dans « Paramètres » ; toute langue sans table propre retombe sur l'anglais ;
    - res/values/strings.xml (anglais, par défaut), values-fr et values-de : description du service d'accessibilité et
      libellé du service de saisie que la personne voit dans les réglages d'Android."""
    colonnes = {"fr": 1, "en": 2, "de": 3}
    for code, i in colonnes.items():
        fichier = racine / ("src/lang/%s.rs" % code)
        s = lire(fichier)
        assert "cdip_service_stopped" not in s, "traductions déjà ajoutées (%s.rs)" % code
        fin = "    ].iter().cloned().collect();\n"
        assert s.count(fin) == 1, "fin de table introuvable (%s.rs)" % code
        lignes = "".join('        ("%s", "%s"),\n' % (t[0], t[i].replace("{nom}", nom)) for t in TRADUCTIONS)
        ecrire(fichier, s.replace(fin, lignes + fin))

    res = racine / "flutter/android/app/src/main/res"
    defaut = res / "values/strings.xml"
    s = lire(defaut)
    assert "cdip_service_saisie" not in s, "textes Android déjà ajoutés (strings.xml)"
    ajout = "".join('    <string name="%s">%s</string>\n' % (k, v.replace("{nom}", nom))
                    for k, v in TEXTES_ANDROID[""].items())
    assert s.count("</resources>") == 1, "strings.xml inattendu"
    ecrire(defaut, s.replace("</resources>", ajout + "</resources>"))
    for code in ("fr", "de"):
        dossier = res / ("values-" + code)
        dossier.mkdir(exist_ok=True)
        lignes = "".join('    <string name="%s">%s</string>\n' % (k, v.replace("{nom}", nom))
                         for k, v in TEXTES_ANDROID[code].items())
        ecrire(dossier / "strings.xml", '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + lignes
               + "</resources>\n")


def corriger_image_apres_autorisation(racine: pathlib.Path) -> None:
    """L'image part vers l'aidant même si la fenêtre de capture a d'abord été refermée sans être acceptée.

    Constaté le 22/12/2026 sur la Tab 60 : la première fenêtre d'Android a été refermée (l'application oubliait alors
    qu'un aidant attendait), puis l'autorisation donnée avec le bouton orange ne relançait pas la capture : l'aidant
    restait devant le message « écran pas encore partagé ». Le service retient désormais qu'un aidant est connecté,
    jusqu'à « stop_capture » (plus aucun aidant), et démarre la capture à chaque nouvelle autorisation."""
    service = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/MainService.kt"
    s = lire(service)
    s = remplacer_exactement(
        s,
        "    private var captureRestartPending = false\n",
        "    private var captureRestartPending = false\n"
        "    // Assistance CDIP : un aidant est connecte et attend l'image (jusqu'a stop_capture)\n"
        "    @Volatile private var aidantAttendImage = false\n",
        "repère de l'aidant connecté (MainService.kt)")
    s = remplacer_exactement(
        s,
        "                        if (!isFileTransfer && !isStart) {\n",
        "                        if (!isFileTransfer) aidantAttendImage = true\n"
        "                        if (!isFileTransfer && !isStart) {\n",
        "aidant accepté (MainService.kt)")
    s = remplacer_exactement(
        s,
        '                Log.d(logTag, "from rust:stop_capture")\n',
        '                Log.d(logTag, "from rust:stop_capture")\n'
        "                aidantAttendImage = false\n",
        "plus d'aidant (MainService.kt)")
    s = remplacer_exactement(
        s,
        "        val restartCapture = wasCapturing || captureRestartPending\n",
        "        val restartCapture = wasCapturing || captureRestartPending || aidantAttendImage\n",
        "capture démarrée dès la nouvelle autorisation (MainService.kt)")
    ecrire(service, s)


def remplacer_exactement(texte: str, ancien: str, nouveau: str, etiquette: str) -> str:
    assert texte.count(ancien) == 1, "motif introuvable ou multiple : " + etiquette
    return texte.replace(ancien, nouveau)


RUST_AUTORISATION = r'''// SPDX-License-Identifier: AGPL-3.0-only
// Copyright (C) 2026 CDIP
//! Assistance CDIP : la demande de prise de contrôle doit être autorisée par le serveur d'assistance.

use hbb_common::{config::Config, log, serde_json, tokio};
use std::time::{Duration, Instant};

const URL: &str = "https://CDIP_HOTE/autorisation-assistance";
// délai de tout l'échange, création du client comprise
const DELAI: Duration = Duration::from_secs(8);
// durée de validité maximale retenue, en secondes
const VALIDITE_MAX: u64 = 4 * 3600;
// motifs rendus à l'appelant
const REFUS: &str = "cdip_refused";
const INDISPONIBLE: &str = "cdip_unavailable";

/// Autorisation accordée par le serveur : ce qui s'affiche à l'écran vient de lui.
pub(super) struct Autorisation {
    pub(super) jeton: String,
    pub(super) nom: String,
    pub(super) identifiant: String,
    pub(super) fin: Instant,
}

/// Fait vérifier par le serveur le jeton présenté par l'appelant. L'erreur est le motif à lui rendre.
pub(super) async fn verifier(hwid: &[u8]) -> Result<Autorisation, &'static str> {
    if hwid.len() != 43
        || !hwid
            .iter()
            .all(|c| c.is_ascii_alphanumeric() || *c == b'-' || *c == b'_')
    {
        return Err(REFUS);
    }
    let jeton = std::str::from_utf8(hwid).map_err(|_| REFUS)?;
    match tokio::time::timeout(DELAI, interroger(jeton)).await {
        Ok(resultat) => resultat,
        Err(_) => {
            log::warn!("autorisation d'assistance : délai dépassé");
            Err(INDISPONIBLE)
        }
    }
}

async fn interroger(jeton: &str) -> Result<Autorisation, &'static str> {
    // client à certificat strict : jamais de repli sur un certificat non vérifié
    let client = crate::hbbs_http::create_http_client_async_with_url_strict(URL)
        .await
        .map_err(|_| INDISPONIBLE)?;
    let reponse = client
        .post(URL)
        .header("Content-Type", "application/x-www-form-urlencoded")
        .body(format!("id={}&jeton={}", Config::get_id(), jeton))
        .send()
        .await
        .map_err(|e| {
            log::warn!("autorisation d'assistance : serveur injoignable : {}", e);
            INDISPONIBLE
        })?;
    match reponse.status().as_u16() {
        200 => {}
        400 | 403 => return Err(REFUS),
        code => {
            log::warn!("autorisation d'assistance : réponse {}", code);
            return Err(INDISPONIBLE);
        }
    }
    let corps = reponse.text().await.map_err(|_| INDISPONIBLE)?;
    let v: serde_json::Value = serde_json::from_str(&corps).map_err(|_| INDISPONIBLE)?;
    let (Some(true), Some(nom), Some(role), Some(identifiant), Some(reste)) = (
        v["ok"].as_bool(),
        v["nom"].as_str(),
        v["role"].as_str(),
        v["identifiant"].as_str(),
        v["reste"].as_u64(),
    ) else {
        return Err(INDISPONIBLE);
    };
    if reste == 0 {
        return Err(INDISPONIBLE);
    }
    // un ordinateur n'est pris en main que par le support
    if cfg!(windows) && role != "support" {
        return Err(REFUS);
    }
    Ok(Autorisation {
        jeton: jeton.to_owned(),
        nom: nom.to_owned(),
        identifiant: identifiant.to_owned(),
        fin: Instant::now() + Duration::from_secs(reste.min(VALIDITE_MAX)),
    })
}
'''


def corriger_autorisation(racine: pathlib.Path, hote: str) -> None:
    """Une demande de prise de contrôle n'est présentée à la personne que si le serveur d'assistance l'autorise.

    La demande porte un jeton (champ « hwid » de LoginRequest). Il est vérifié par un POST HTTPS auprès du serveur
    d'assistance (celui de RD_HOST, injecté ici) avant toute fenêtre ; sans réponse positive, la demande est refusée.
    Le nom et l'identifiant affichés sont ceux que le serveur rend, sans image. Le même contrôle est refait au moment
    d'accorder l'accès. Valable pour Android et Windows (Windows : support seulement)."""
    nom_hote = hote.split(":")[0]
    assert re.fullmatch(r"[A-Za-z0-9.-]+", nom_hote), "hôte invalide pour l'autorisation"

    module = racine / "src/server/connection/cdip_autorisation.rs"
    assert not module.exists(), "autorisation déjà appliquée (cdip_autorisation.rs)"
    ecrire(module, RUST_AUTORISATION.replace("CDIP_HOTE", nom_hote))

    connexion = racine / "src/server/connection.rs"
    s = lire(connexion)
    for ancien, nouveau, etiquette in (
        ("mod trusted_devices;\n",
         "mod cdip_autorisation;\n"
         "mod trusted_devices;\n",
         "module"),
        ("    trusted_device: Option<crate::trusted_devices::host::Attempt>,\n",
         "    trusted_device: Option<crate::trusted_devices::host::Attempt>,\n"
         "    cdip: Option<cdip_autorisation::Autorisation>,\n",
         "champ"),
        ("            trusted_device: None,\n",
         "            trusted_device: None,\n"
         "            cdip: None,\n",
         "initialisation"),
        ("        if let Some(message::Union::LoginRequest(lr)) = msg.union {\n",
         "        if let Some(message::Union::LoginRequest(mut lr)) = msg.union {\n",
         "demande de connexion"),
        ("            if !crate::common::is_direct_ip_access(&lr.username) && lr.username != Config::get_id()\n"
         "            {\n"
         "                self.send_login_error(crate::client::LOGIN_MSG_OFFLINE)\n"
         "                    .await;\n"
         "                return false;\n"
         "            }\n",
         "            if !crate::common::is_direct_ip_access(&lr.username) && lr.username != Config::get_id()\n"
         "            {\n"
         "                self.send_login_error(crate::client::LOGIN_MSG_OFFLINE)\n"
         "                    .await;\n"
         "                return false;\n"
         "            }\n"
         "\n"
         "            // Assistance CDIP : demande autorisée par le serveur, avant toute fenêtre.\n"
         "            // Même jeton encore valide sur cette connexion : pas de second appel.\n"
         "            if !self.cdip.as_ref().map_or(false, |a| {\n"
         "                a.fin > std::time::Instant::now() && a.jeton.as_bytes() == &lr.hwid[..]\n"
         "            }) {\n"
         "                self.cdip = None;\n"
         "                match cdip_autorisation::verifier(&lr.hwid).await {\n"
         "                    Ok(a) => self.cdip = Some(a),\n"
         "                    Err(motif) => {\n"
         "                        self.send_login_error(motif).await;\n"
         "                        sleep(1.).await;\n"
         "                        return false;\n"
         "                    }\n"
         "                }\n"
         "            }\n"
         "            // nom, identifiant et image : ceux du serveur, jamais ceux de l'appelant\n"
         "            if let Some(a) = self.cdip.as_ref() {\n"
         "                lr.my_name = a.nom.clone();\n"
         "                lr.my_id = a.identifiant.clone();\n"
         "            }\n"
         "            self.lr.my_name = lr.my_name.clone();\n"
         "            self.lr.my_id = lr.my_id.clone();\n"
         "            self.lr.avatar.clear();\n"
         "            self.lr.hwid = Default::default();\n",
         "vérification avant la fenêtre"),
        ("    async fn send_logon_response_and_keep_alive(&mut self) -> bool {\n"
         "        if self.authorized {\n"
         "            return true;\n"
         "        }\n",
         "    async fn send_logon_response_and_keep_alive(&mut self) -> bool {\n"
         "        if self.authorized {\n"
         "            return true;\n"
         "        }\n"
         "        // Assistance CDIP : aucun accès sans autorisation en cours de validité, quel que soit le chemin\n"
         "        if !self\n"
         "            .cdip\n"
         "            .as_ref()\n"
         "            .map_or(false, |a| a.fin > std::time::Instant::now())\n"
         "        {\n"
         "            self.send_login_error(\"cdip_refused\").await;\n"
         "            return false;\n"
         "        }\n",
         "verrou avant l'accès"),
    ):
        s = remplacer_exactement(s, ancien, nouveau, "autorisation, %s (connection.rs)" % etiquette)
    ecrire(connexion, s)


def corriger_reception_seule(racine: pathlib.Path) -> None:
    """L'application ne sert qu'à recevoir de l'aide : aucune prise de main sur un autre appareil."""
    config = racine / "libs/hbb_common/src/config.rs"
    s = lire(config)
    s = remplacer_exactement(
        s, "    pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = Default::default();\n",
        "    pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([\n"
        "        (\"conn-type\".to_string(), \"incoming\".to_string()),\n"
        "    ]));\n", "réception seule (config.rs)")
    ecrire(config, s)


def corriger_image_doublee(racine: pathlib.Path) -> None:
    """Image entière dès la première prise de contrôle, sous Android 14 et plus.

    Constaté le 24/12/2026 sur la Tab 60 : à la première prise de contrôle après l'ouverture de l'application, l'aidant
    ne voyait que le quart haut gauche de l'écran, agrandi. La capture démarre en pleine taille (1280 x 800), puis
    redémarre aussitôt en demi-taille (640 x 400) sur le même écran virtuel. Android ne recalcule l'échelle de la
    recopie que s'il voit cet écran virtuel éteint, puis rallumé ; or l'arrêt et la reprise se suivaient en quelques
    millisecondes, et il gardait l'échelle de la pleine taille. Même risque quand la tablette est tournée.
    Désormais, si la taille change, le service attend, surface retirée, qu'Android annonce la nouvelle taille de l'écran
    virtuel : il l'annonce pendant qu'il traite l'extinction, juste avant d'arrêter l'ancienne recopie, d'où 50 ms de
    marge (y compris quand la nouvelle taille est annoncée dès la première lecture : vu le 25/12/2026 avec la version
    2040). L'attente est plafonnée à une seconde. Une rotation survenue pendant l'attente patiente à son tour
    (updateScreenInfo synchronisé) : sinon l'image partirait avec les dimensions de l'ancienne orientation."""
    service = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/MainService.kt"
    s = lire(service)
    s = remplacer_exactement(
        s,
        "                existingDisplay.resize(SCREEN_INFO.width, SCREEN_INFO.height, SCREEN_INFO.dpi)\n"
        "                existingDisplay.setSurface(s)\n",
        "                changerTailleEcran(existingDisplay, SCREEN_INFO.width, SCREEN_INFO.height, SCREEN_INFO.dpi)\n"
        "                existingDisplay.setSurface(s)\n",
        "attente avant de rebrancher l'image (MainService.kt)")
    s = remplacer_exactement(
        s,
        "    private fun handleVirtualDisplayFailure(): Boolean {\n",
        "    // Assistance CDIP : l'ecran virtuel est ici sans surface, donc eteint (stopCapture). Android annonce la nouvelle\n"
        "    // taille pendant qu'il traite cette extinction, juste avant d'arreter l'ancienne recopie : l'attendre, avec\n"
        "    // 50 ms de marge, fait repartir la recopie a la bonne echelle. La taille est comparee avant resize : Android\n"
        "    // l'annonce parfois si vite que la premiere lecture la donne deja, et la marge reste necessaire.\n"
        "    @Suppress(\"DEPRECATION\")\n"
        "    private fun changerTailleEcran(ecran: VirtualDisplay, largeur: Int, hauteur: Int, dpi: Int) {\n"
        "        val taille = android.graphics.Point()\n"
        "        ecran.display.getRealSize(taille)\n"
        "        val change = taille.x != largeur || taille.y != hauteur\n"
        "        ecran.resize(largeur, hauteur, dpi)\n"
        "        if (!change) {\n"
        "            return\n"
        "        }\n"
        "        val debut = android.os.SystemClock.uptimeMillis()\n"
        "        while (true) {\n"
        "            ecran.display.getRealSize(taille)\n"
        "            val duree = android.os.SystemClock.uptimeMillis() - debut\n"
        "            if (taille.x == largeur && taille.y == hauteur) {\n"
        "                Log.d(logTag, \"ecran virtuel en ${largeur}x$hauteur apres $duree ms\")\n"
        "                android.os.SystemClock.sleep(50)\n"
        "                return\n"
        "            }\n"
        "            if (duree >= 1000) {\n"
        "                Log.w(logTag, \"ecran virtuel reste en ${taille.x}x${taille.y}, ${largeur}x$hauteur attendu\")\n"
        "                return\n"
        "            }\n"
        "            android.os.SystemClock.sleep(10)\n"
        "        }\n"
        "    }\n"
        "\n"
        "    private fun handleVirtualDisplayFailure(): Boolean {\n",
        "attente de la nouvelle taille (MainService.kt)")
    s = remplacer_exactement(
        s,
        "    private fun updateScreenInfo(orientation: Int) {\n",
        "    // Assistance CDIP : une rotation attend la fin d'un demarrage de capture en cours\n"
        "    @Synchronized\n"
        "    private fun updateScreenInfo(orientation: Int) {\n",
        "rotation pendant un démarrage (MainService.kt)")
    ecrire(service, s)


def corriger_image_rotation(racine: pathlib.Path) -> None:
    """Image nette après une rotation de la tablette pendant une prise de contrôle.

    Constaté le 25/12/2026 sur la Tab 60 (une rotation sur huit) : image brouillée chez l'aidant, qui restait affichée
    tant que l'écran de la tablette ne changeait pas. RustDesk ne compare la taille de l'écran à celle de sa capture
    qu'une fois par seconde ; d'ici là, une image 400 x 640 était lue comme une image 640 x 400 (même nombre d'octets).
    Désormais la taille est comparée à chaque image : si elle a changé, l'image n'est pas lue et la capture redémarre
    aussitôt avec la bonne taille (chemin d'erreur existant de video_service.rs : « SWITCH »).
    Encore faut-il que cette image serve ensuite, car Android n'en envoie une que si l'écran change :
      - ffi.rs jetait toute image de plus de 100 ms, or la capture met plus de temps à redémarrer. Ce délai protégeait
        la lecture directe de la mémoire d'Android ; l'image est maintenant copiée, et effacée à l'arrêt de la capture
        (setFrameRawEnable) : la dernière reçue est toujours celle de l'écran ;
      - une image déjà lue était oubliée, or la capture redémarre souvent une seconde fois juste après une rotation
        (OPTION_REFRESH), et aussi à l'arrivée d'un second aidant : ffi.rs la garde, une nouvelle capture la relit ;
      - MainService.kt ignorait les images reçues pendant le démarrage de la capture et du son : elles sont acceptées
        dès que l'image est demandée à Android."""
    capture = racine / "libs/scrap/src/common/android.rs"
    s = lire(capture)
    s = remplacer_exactement(
        s,
        "        if get_video_raw(&mut self.rgba, &mut self.saved_raw_data).is_some() {\n",
        "        // Assistance CDIP : apres une rotation, l'image en attente a deja la nouvelle taille. Ne pas la lire avec\n"
        "        // l'ancienne : l'erreur (autre que WouldBlock) fait redemarrer la capture, qui la lira. Le verrou est garde\n"
        "        // pendant la lecture : refresh_size() est appele entre l'arret et la reprise de la capture.\n"
        "        let taille = SCREEN_SIZE.lock().unwrap();\n"
        "        if (taille.0 as usize, taille.1 as usize) != (self.width(), self.height()) {\n"
        "            return Err(io::Error::new(\n"
        "                io::ErrorKind::Other,\n"
        "                \"screen size changed\",\n"
        "            ));\n"
        "        }\n"
        "        let recue = get_video_raw(&mut self.rgba, &mut self.saved_raw_data).is_some();\n"
        "        drop(taille);\n"
        "        if recue {\n",
        "taille comparée à chaque image (android.rs)")
    s = remplacer_exactement(
        s,
        "    pub fn new(display: Display) -> io::Result<Capturer> {\n",
        "    pub fn new(display: Display) -> io::Result<Capturer> {\n"
        "        // Assistance CDIP : Android n'envoie rien si l'ecran ne change pas, repartir de la derniere image recue\n"
        "        reuse_last_video_raw();\n",
        "dernière image relue par une nouvelle capture (android.rs)")
    ecrire(capture, s)

    memoire = racine / "libs/scrap/src/android/ffi.rs"
    s = lire(memoire)
    s = remplacer_exactement(
        s,
        "const MAX_VIDEO_FRAME_TIMEOUT: Duration = Duration::from_millis(100);\n",
        "// Assistance CDIP : la derniere image recue est toujours celle de l'ecran, quel que soit son age\n"
        "const MAX_VIDEO_FRAME_TIMEOUT: Duration = Duration::MAX;\n",
        "dernière image conservée (ffi.rs)")
    s = remplacer_exactement(
        s,
        "        std::mem::swap(dst, &mut self.data);\n"
        "        Some(())\n",
        "        // Assistance CDIP : copie, pour que reuse_last_video_raw() puisse rendre cette image a une nouvelle capture\n"
        "        dst.clear();\n"
        "        dst.extend_from_slice(&self.data);\n"
        "        Some(())\n",
        "image gardée après lecture (ffi.rs)")
    s = remplacer_exactement(
        s,
        "pub fn get_video_raw<'a>(",
        "// Assistance CDIP : rend de nouveau lisible la derniere image recue (effacee par setFrameRawEnable)\n"
        "pub fn reuse_last_video_raw() {\n"
        "    if let Ok(mut raw) = VIDEO_RAW.lock() {\n"
        "        raw.ready = raw.enable && !raw.data.is_empty();\n"
        "    }\n"
        "}\n"
        "\n"
        "pub fn get_video_raw<'a>(",
        "dernière image de nouveau lisible (ffi.rs)")
    ecrire(memoire, s)

    service = racine / "flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/MainService.kt"
    s = lire(service)
    s = remplacer_exactement(
        s,
        "        checkMediaPermission()\n"
        "        _isStart = true\n"
        "        FFI.setFrameRawEnable(\"video\",true)\n",
        "        checkMediaPermission()\n",
        "image acceptée après le son (MainService.kt)")
    s = remplacer_exactement(
        s,
        "        val videoStarted = if (useVP9) {\n",
        "        // Assistance CDIP : accepter l'image avant de la demander a Android, sinon la premiere peut etre perdue\n"
        "        FFI.setFrameRawEnable(\"video\",true)\n"
        "        _isStart = true\n"
        "        val videoStarted = if (useVP9) {\n",
        "image acceptée avant la capture (MainService.kt)")
    s = remplacer_exactement(
        s,
        "        if (!videoStarted) {\n",
        "        if (!videoStarted) {\n"
        "            FFI.setFrameRawEnable(\"video\",false)\n"
        "            _isStart = false\n",
        "capture non démarrée (MainService.kt)")
    ecrire(service, s)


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
    etiquette = os.environ.get("VERSION_LABEL", "").strip()
    assert re.fullmatch(r"[0-9A-Za-z.+-]{0,20}", etiquette), "VERSION_LABEL invalide"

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
    s = s.replace('android:label="RustDesk Input"', 'android:label="@string/cdip_service_saisie"')
    s = s.replace('android:label="RustDesk"', 'android:label="%s"' % nom)
    ecrire(manifeste, s)

    # 4. textes de l'application
    textes = racine / "flutter/android/app/src/main/res/values/strings.xml"
    s = lire(textes)
    assert "RustDesk" in s, "strings.xml inattendu"
    ecrire(textes, s.replace("RustDesk", nom))

    # 5. démarrage du service sans demande de dossier, saisie à distance proposée d'emblée
    corriger_demarrage_service(racine)

    # 6. nom visible de l'application (notification, message au démarrage, textes français)
    corriger_noms_visibles(racine, nom)

    # 7. application sans compte : ni carnet d'adresses, ni appareils accessibles, ni connexion
    corriger_sans_compte(racine)

    # 8. plus de mention ni de lien du site de l'éditeur, sauf la mention légale imposée par la licence
    corriger_a_propos(racine, hote)

    # 9. page Paramètres épurée, numéro de version de l'application
    corriger_reglages(racine, os.environ.get("VERSION_LABEL", "").strip())

    # 10. curseur distant affiché et suivi par défaut
    corriger_curseur(racine)

    # 11. service de partage d'écran démarré dès l'ouverture de l'application
    corriger_demarrage_auto(racine)

    # 12. barre du bas : seulement « Partage d'écran » et « Paramètres »
    corriger_onglets(racine)

    # 13. annonce de l'identifiant au serveur d'assistance (identifiant machine confié par l'application de gestion)
    corriger_annonce_identifiant(racine, hote, etiquette)

    # 14. plus d'avertissement anti-escroquerie au démarrage du service
    corriger_avertissement(racine)

    # 15. plus de mot de passe : la personne devant la tablette accepte la demande
    corriger_sans_mot_de_passe(racine)

    # 16. interface à gros boutons, bouton Accueil en haut à gauche
    corriger_interface(racine)

    # 17. arrêt automatique du partage 3 minutes après la fin d'une prise de contrôle
    corriger_arret_automatique(racine)

    # 18. page Paramètres épurée, fenêtre d'acceptation à gros boutons
    corriger_finitions(racine)

    # 19. l'application passe au premier plan, en plein écran, à chaque demande de prise de contrôle
    corriger_ouverture_sur_demande(racine)

    # 20. retour automatique à l'application dès qu'une autorisation demandée dans les réglages est accordée
    corriger_retour_apres_autorisation(racine)

    # 21. page de partage sans défilement, un seul bouton d'arrêt pendant une prise de contrôle
    corriger_page_sans_defilement(racine)

    # 22. application en français, en anglais et en allemand (langue du système ou choix dans Paramètres)
    corriger_traductions(racine, nom)

    # 23. plus d'écran noir : fenêtre de capture d'Android jamais recouverte, redemandée si un aidant est accepté sans elle
    corriger_ecran_noir(racine)

    # 24. bouton Accueil vers l'écran d'accueil de la tablette ; « Arrêter le service » de l'icône flottante toujours actif
    corriger_accueil_et_arret(racine)

    # 25. l'image part dès l'autorisation tant qu'un aidant est connecté
    corriger_image_apres_autorisation(racine)

    # 26. demande de prise de contrôle autorisée par le serveur d'assistance avant toute fenêtre
    corriger_autorisation(racine, hote)

    # 27. application en réception seule
    corriger_reception_seule(racine)

    # 28. image entière dès la première prise de contrôle (Android 14 et plus)
    corriger_image_doublee(racine)

    # 29. image nette après une rotation de la tablette
    corriger_image_rotation(racine)

    print("modifications appliquées : serveur, clé, nom « %s », paquet %s, Android %s minimum" % (nom, paquet, sdk_min))


if __name__ == "__main__":
    main()
