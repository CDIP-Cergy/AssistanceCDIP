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
        "\nconst url = '%s';\nconst _mentionLegale = '%s';\n" % (URL_SOURCES, MENTION_LEGALE), "adresse de la page À propos")
    s = remplacer_exactement(s, "              const url = 'https://rustdesk.com/';\n",
                             "              const url = '%s';\n" % URL_SOURCES, "adresse de la fenêtre À propos")
    assert s.count("Text('rustdesk.com',") == 2, "texte du site introuvable dans settings_page.dart"
    s = s.replace("Text('rustdesk.com',", "Text(_mentionLegale,")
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


def remplacer_exactement(texte: str, ancien: str, nouveau: str, etiquette: str) -> str:
    assert texte.count(ancien) == 1, "motif introuvable ou multiple : " + etiquette
    return texte.replace(ancien, nouveau)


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
    s = s.replace('android:label="RustDesk Input"', 'android:label="%s (saisie)"' % nom)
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

    print("modifications appliquées : serveur, clé, nom « %s », paquet %s, Android %s minimum" % (nom, paquet, sdk_min))


if __name__ == "__main__":
    main()
