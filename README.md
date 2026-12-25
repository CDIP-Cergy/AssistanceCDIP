# Assistance CDIP

Client Android d'assistance à distance du CDIP, publié sur Google Play sous le nom **Assistance CDIP**
(paquet `com.cdip.assistance`).

C'est le client Android de [RustDesk](https://github.com/rustdesk/rustdesk) (licence **AGPL-3.0**), avec
quelques modifications de configuration. Ce dépôt contient **uniquement ces modifications** : il ne reprend
pas le code de RustDesk, qui reste celui de son éditeur. Ce projet n'est ni affilié à l'éditeur de RustDesk
ni approuvé par lui ; « RustDesk » est une marque de son propriétaire.

Version de référence : RustDesk [1.5.3](https://github.com/rustdesk/rustdesk/releases/tag/1.5.3).

## Ce qui est modifié

Le script [`appliquer.py`](appliquer.py) modifie les endroits suivants, et rien d'autre :

| Fichier de RustDesk | Modification |
|---|---|
| `libs/hbb_common/src/config.rs` | serveur d'identification par défaut, clé publique du serveur, nom de l'application |
| `libs/hbb_common/src/config.rs` (suite) | « Afficher le curseur distant » et « Suivre le curseur distant » activés par défaut |
| `flutter/android/app/build.gradle` | `applicationId` = `com.cdip.assistance` (le `namespace` du code est inchangé) ; `minSdkVersion` 24 (Android 7.0), exigé par la protection automatique de Google Play |
| `flutter/android/app/src/main/AndroidManifest.xml` | libellés de l'application et du service de saisie |
| `flutter/android/app/src/main/res/values/strings.xml` | textes qui citent le nom de l'application |
| `flutter/lib/models/server_model.dart` | démarrage du service sans demande de dossier (dossier de partage de l'application), saisie à distance autorisée par défaut, explication d'activation de l'accessibilité proposée d'emblée |
| `flutter/android/.../MainService.kt`, `BootReceiver.kt`, `src/lang/fr.rs` | nom de l'application dans la notification du service, le message au démarrage et les textes français |
| `flutter/lib/models/peer_tab_model.dart`, `flutter/lib/mobile/pages/settings_page.dart` | application sans compte : plus de carnet d'adresses, d'« appareils accessibles » ni de connexion |
| `flutter/lib/mobile/pages/settings_page.dart`, `flutter/lib/common.dart`, `flutter/lib/mobile/pages/connection_page.dart` | plus de mention ni de lien du site de l'éditeur : seule reste la mention légale imposée par la licence (AGPL-3.0) ; la déclaration de confidentialité mène à la page du serveur du CDIP ; bandeau de mise à jour retiré |
| `flutter/lib/mobile/pages/settings_page.dart` (suite) | page Paramètres épurée (réglages réseau et avancés retirés) et version affichée propre à l'application (variable `VERSION_LABEL`) |
| `flutter/lib/mobile/pages/home_page.dart`, `flutter/lib/models/server_model.dart` | service de partage d'écran démarré dès l'ouverture de l'application ; barre du bas réduite à « Partage d'écran » et « Paramètres » |
| `flutter/android/.../MainActivity.kt`, `flutter/lib/models/server_model.dart`, `flutter/lib/mobile/pages/home_page.dart` | l'application annonce son identifiant au serveur d'assistance du CDIP, avec l'identifiant machine que l'application de gestion de la tablette lui confie dans sa configuration gérée (clés `id_materiel` et `mac_materiel`) ; sans cette configuration, rien n'est envoyé |
| `flutter/lib/mobile/pages/server_page.dart` | plus de fenêtre d'avertissement anti-escroquerie au démarrage du service : il démarre directement |
| `libs/hbb_common/src/config.rs` (suite) | plus de mot de passe : mode d'acceptation « clic » imposé, la personne devant la tablette appuie sur « Accepter » (aucun mot de passe affiché ni demandé) |
| `flutter/lib/mobile/pages/home_page.dart`, `flutter/lib/mobile/pages/server_page.dart` (suite) | interface à gros boutons : bouton « Accueil » en haut à droite (le coin gauche est pris par le bouton flottant de Facilotab), textes agrandis, état et identifiant en grand (en paysage : identifiant à droite de l'état, pour que la demande de contrôle reste visible), bouton « Démarrer / Arrêter le partage », boutons « Accepter » / « Refuser » en grand, deux autorisations en évidence, plus de menu de sécurité |
| `flutter/lib/mobile/pages/server_page.dart` | page de partage d'écran sans défilement : en paysage la demande de contrôle et les autorisations sont côte à côte sous l'état et l'identifiant, le contenu est réduit plutôt que coupé ; un seul bouton rouge pendant une prise de contrôle, « Arrêter le partage » (il ferme la connexion de l'aidant puis arrête le service), le bouton « Déconnecter » est retiré |
| `flutter/lib/models/server_model.dart` (suite) | arrêt automatique du partage 3 minutes après la fin d'une prise de contrôle (plus aucun aidant connecté) : le service est arrêté, l'icône flottante de bordure disparaît et l'application se ferme ; une nouvelle connexion annule le compte à rebours |
| `flutter/lib/mobile/pages/settings_page.dart` (suite), `flutter/lib/models/server_model.dart` (suite) | page « Paramètres » réduite à la langue, au thème et à « À propos » (plus de proxy, « Déployer », « hole punching », codec, enregistrement) ; fenêtre « Acceptez-vous ? » d'une demande de connexion avec de gros boutons « Refuser » / « Accepter » |
| `flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/MainService.kt` | à chaque demande de prise de contrôle, l'application passe d'elle-même au premier plan, en plein écran (fenêtre « Acceptez-vous ? » visible sans toucher la petite notification) |
| `flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/common.kt` | quand une autorisation est demandée dans les réglages d'Android (affichage par-dessus les autres applications, saisie à distance), l'application surveille l'autorisation et revient d'elle-même au premier plan dès qu'elle est accordée, sans que la personne touche « Retour » plusieurs fois |
| `src/lang/fr.rs`, `en.rs`, `de.rs`, `flutter/android/app/src/main/res/values*/strings.xml`, `AndroidManifest.xml`, et les écrans ci-dessus | application en français, en anglais et en allemand : les textes ajoutés passent par `translate()` (clés `cdip_…`), langue du système ou choix dans « Paramètres », anglais pour toute autre langue ; description et libellé du service de saisie traduits dans les réglages d'accessibilité d'Android |
| `src/server/connection.rs`, `src/server/connection/cdip_autorisation.rs` | une demande de prise de contrôle doit être autorisée par le serveur d'assistance : il est interrogé avant toute fenêtre et donne le nom et l'identifiant affichés (sans image) ; sans son accord, ou s'il est injoignable, la demande est refusée |
| `libs/hbb_common/src/config.rs` (suite) | ni accès direct par adresse IP ni découverte sur le réseau local ; application en réception seule (aucune prise de main sur un autre appareil) |
| `flutter/android/app/src/main/kotlin/com/carriez/flutter_hbb/MainService.kt` (suite) | image entière dès la première prise de contrôle sous Android 14 et plus : quand la taille de l'image change, la recopie d'écran n'est relancée qu'une fois l'ancienne arrêtée par Android |
| `libs/scrap/src/common/android.rs`, `libs/scrap/src/android/ffi.rs`, `flutter/android/.../MainService.kt` (suite) | image nette après une rotation de la tablette : la taille de l'écran est comparée à chaque image (et non une fois par seconde), et la dernière image reçue est gardée pour être relue quand la capture redémarre (rotation, second aidant) alors que l'écran ne bouge plus |

Pour le client Windows, [`appliquer_windows.py`](appliquer_windows.py) reprend le serveur, la clé, le nom, l'acceptation
par clic, la réception seule et l'autorisation par le serveur d'assistance (support seulement).

Le script [`icones.py`](icones.py) remplace les icônes de l'application (icône classique, ronde, adaptative et
icône de notification, cinq densités) par le logo `icone/logo-cdip.png` ; avec `--play <dossier>`, il produit aussi
les visuels de la fiche Google Play (icône 512 x 512 et graphique 1024 x 500). Il demande Pillow.

Le serveur d'identification et sa clé publique ne sont pas publiés ici : ils sont fournis à la compilation
par les variables d'environnement `RD_HOST` et `RD_KEY`. Le serveur lui-même est le serveur standard de
RustDesk (`rustdesk-server`), non modifié.

## Compiler

1. Cloner RustDesk à la version voulue, avec ses sous-modules :

   ```
   git clone --branch 1.5.3 --recurse-submodules https://github.com/rustdesk/rustdesk
   ```

2. Appliquer les modifications, depuis la racine du clone :

   ```
   RD_HOST=<hôte du serveur> RD_KEY=<clé publique du serveur> python3 /chemin/vers/appliquer.py .
   ```

   Variables facultatives : `APP_LABEL` (défaut `Assistance CDIP`), `APP_ID` (défaut `com.cdip.assistance`).

3. Compiler l'application Android comme le fait la compilation officielle de RustDesk pour la même version
   (fichiers `.github/workflows/flutter-build.yml` et `bridge.yml` de RustDesk) : génération du pont
   `flutter_rust_bridge`, dépendances `vcpkg`, bibliothèque Rust par `cargo-ndk`, puis
   `flutter build appbundle` (ou `flutter build apk`). Pour la version 1.5.3 : Flutter 3.24.5 (pont :
   3.22.3), Rust 1.75, NDK r28c, `cargo-ndk` 3.1.2.

4. Signer le résultat avec votre propre clé : la clé de signature de l'éditeur n'est pas publiée.

## Licence

**Exception : le logo.** Le fichier `icone/logo-cdip.png` est le logo du CDIP, une marque du CDIP : il n'est
pas couvert par la licence ci-dessous et ne peut pas être réutilisé pour un autre produit.

Les fichiers de ce dépôt sont publiés sous licence **GNU Affero General Public License v3.0 uniquement**
(`AGPL-3.0-only`, voir [`LICENSE`](LICENSE)), comme RustDesk. Copyright (C) 2026 CDIP. Toute personne qui reçoit l'application peut obtenir ici les
modifications apportées, et les sources de RustDesk sont celles de l'éditeur, à la version indiquée.
