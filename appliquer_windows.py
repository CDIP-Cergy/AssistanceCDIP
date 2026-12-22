#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 CDIP
"""
Assistance CDIP pour Windows : modifications appliquées aux sources de RustDesk (AGPL-3.0).

    RD_HOST=<hote> RD_KEY=<cle publique> python appliquer_windows.py [dossier-des-sources]

Ne reprend de appliquer.py (Android) que ce qui vaut aussi pour un ordinateur : serveur, clé publique, nom, curseur
distant, et aucune demande de mot de passe (la personne devant le PC accepte la demande par un clic). Les écrans
Android ne sont pas touchés. L'écran d'accueil et la barre de titre prennent les couleurs du CDIP. L'icône devient le logo CDIP (Pillow requis).

En plus : l'application ne sert qu'à RECEVOIR de l'aide (pas de prise de main sur un autre appareil), et elle propose au
client ses nom, prénom et adresse e-mail, repris de la base de registre des logiciels CDIP ; il les valide (ou corrige),
ils sont envoyés au serveur d'assistance (https://<RD_HOST>/identite-pc) pour que l'aide reconnaisse la bonne personne.

La personne qui aide peut aussi échanger des fichiers pendant la prise en main acceptée. APP_VERSION (facultatif) : numéro
affiché en bas à droite de la fenêtre.

Les coordonnées envoyées sont signées avec la clé que RustDesk a créée pour ce PC et enregistrée sur le serveur d'assistance :
personne ne peut les changer depuis un autre ordinateur. La clé privée ne quitte pas le PC.
"""
import os
import pathlib
import re
import sys

from appliquer import corriger_curseur, corriger_sans_mot_de_passe, ecrire, lire, remplacer_exactement


# lecture de la base de registre, appelée depuis l'interface par main_get_common_sync("cdip-identite")
RUST_IDENTITE = r'''
/// Assistance CDIP : nom, prénom et adresse que les logiciels CDIP ont déjà enregistrés sur ce PC (JSON).
#[cfg(target_os = "windows")]
fn cdip_identite() -> String {
    use winreg::{enums::HKEY_CURRENT_USER, RegKey};
    let hkcu = RegKey::predef(HKEY_CURRENT_USER);
    let lire = |cle: &str, valeur: &str| -> String {
        hkcu.open_subkey(cle)
            .and_then(|k| k.get_value::<String, _>(valeur))
            .map(|v| v.trim().to_string())
            .unwrap_or_default()
    };
    // millésimes de Généatique présents, le plus récent d'abord
    let mut millesimes: Vec<String> = hkcu
        .open_subkey("Software\\CDIP")
        .map(|k| k.enum_keys().flatten().filter(|n| n.starts_with("Geneatique")).collect())
        .unwrap_or_default();
    millesimes.sort();
    millesimes.reverse();

    let premier = |sources: &[(String, &str)]| -> String {
        sources.iter().map(|(c, v)| lire(c, v)).find(|v| !v.is_empty()).unwrap_or_default()
    };
    let racine = "Software\\CDIP".to_string();
    let mut noms: Vec<String> = millesimes
        .iter()
        .map(|m| format!("Software\\CDIP\\{}\\Commande Arbre", m))
        .collect();
    noms.push(racine.clone());
    noms.push("Software\\CDIP\\StudioScrap8\\InfosClient".to_string());
    let (mut nom, mut prenom) = (String::new(), String::new());
    for cle in &noms {
        nom = lire(cle, "Nom");
        if !nom.is_empty() {
            prenom = lire(cle, "Prenom");
            break;
        }
    }
    // même ordre que Généatique pour l'adresse : boutique, réglages du logiciel, puis le reste
    let mut adresses: Vec<(String, &str)> = vec![("Software\\CDIP\\Boutique".to_string(), "MAIL_GW")];
    adresses.extend(millesimes.iter().map(|m| (format!("Software\\CDIP\\{}\\Main", m), "EMailUtilisateur")));
    adresses.push((racine, "MAIL_GW"));
    adresses.extend(millesimes.iter().map(|m| (format!("Software\\CDIP\\{}\\Commande Arbre", m), "Mail")));
    serde_json::json!({"nom": nom, "prenom": prenom, "email": premier(&adresses)}).to_string()
}
'''

# signature des coordonnées, appelée depuis l'interface par main_get_common("cdip-signature:" + texte)
RUST_SIGNATURE = r'''
/// Assistance CDIP : signe les coordonnées avec la clé de ce PC (Ed25519, en base64). Vide tant que le serveur
/// d'assistance n'a pas confirmé cette clé. Le début du texte est fixé ici : l'interface ne peut rien faire signer d'autre.
#[cfg(target_os = "windows")]
mod cdip_signature {
    use crate::ipc::{connect, Data};
    use hbb_common::{sodiumoxide::crypto::sign, tokio, ResultType};

    // la clé est demandée au processus connecté au serveur, comme l'identifiant (ipc::get_id) : la lire dans la
    // configuration pourrait en créer une seconde au premier lancement
    async fn demander_cle() -> ResultType<Option<Data>> {
        let mut c = connect(1_000, "").await?;
        c.send(&Data::ConfirmedKey(None)).await?;
        c.next_timeout(1_000).await
    }

    #[tokio::main(flavor = "current_thread")]
    pub async fn signer(texte: &str) -> String {
        if let Ok(Some(Data::ConfirmedKey(Some((sk, _))))) = demander_cle().await {
            if let Some(sk) = sign::SecretKey::from_slice(&sk) {
                let message = format!("cdip-identite-pc/1\n{}", texte);
                // sign() rend la signature (64 octets) suivie du message
                return crate::common::encode64(&sign::sign(message.as_bytes(), &sk)[..sign::SIGNATUREBYTES]);
            }
        }
        String::new()
    }
}
'''

DART_IDENTITE = r'''
// --- Assistance CDIP : un seul écran, à la place de celui de RustDesk (saisie des coordonnées, puis attente) -------------
const _cdipEncre = Color(0xFF40465C);
const _cdipGris = Color(0xFF5B6177);
const _cdipVert = Color(0xFF1F7F7D);
const _cdipTurquoise = Color(0xFF3AB4B2);
const _cdipTrait = Color(0xFFC5CBD5);
// taille attendue par getIncomingOnlyHomeSize(), qui y ajoute la barre de titre et les marges
const _cdipTaille = Size(420, 570);

Future<bool> _cdipEnvoyer(Map<String, String> qui) async {
  var decalage = 0; // horloge du serveur moins celle du PC, en secondes : beaucoup de PC sont mal réglés
  for (var essai = 0; essai < 10; essai++) {
    final id = (await bind.mainGetMyId()).replaceAll(' ', '');
    final heure = '${DateTime.now().millisecondsSinceEpoch ~/ 1000 + decalage}';
    final signature = await bind.mainGetCommon(
        key: 'cdip-signature:${[id, heure, qui['prenom'], qui['nom'], qui['email']].join('\n')}');
    // sans signature (clé pas encore confirmée), on attend une minute, puis on envoie quand même
    if (RegExp(r'^[0-9]{6,12}$').hasMatch(id) && (signature.isNotEmpty || essai > 5)) {
      final client = HttpClient()..connectionTimeout = const Duration(seconds: 10);
      try {
        final requete = await client.postUrl(Uri.parse('https://CDIP_HOTE/identite-pc'));
        requete.headers.contentType = ContentType('application', 'x-www-form-urlencoded', charset: 'utf-8');
        requete.write(Uri(queryParameters: {...qui, 'id': id, 'heure': heure, 'signature': signature}).query);
        final reponse = await requete.close();
        final corps = await reponse.transform(utf8.decoder).join();
        if (reponse.statusCode == 200) return true;
        final serveur = jsonDecode(corps)['heure'];
        if (serveur is int) decalage = serveur - DateTime.now().millisecondsSinceEpoch ~/ 1000;
      } catch (e) {
        debugPrint('coordonnees non envoyees: $e');
      } finally {
        client.close();
      }
    }
    await Future.delayed(Duration(seconds: 3 + essai * 3));
  }
  return false;
}

class CdipAccueil extends StatefulWidget {
  const CdipAccueil({Key? key, this.erreur = ''}) : super(key: key);
  final String erreur;

  @override
  State<CdipAccueil> createState() => _CdipAccueilState();
}

class _CdipAccueilState extends State<CdipAccueil> {
  final _prenom = TextEditingController();
  final _nom = TextEditingController();
  final _email = TextEditingController();
  var _saisie = false;
  var _manque = false;
  var _etat = 0; // 1 : prêt, 0 : connexion en cours, -1 : pas de liaison avec le serveur
  Timer? _minuterie;

  Map<String, String> _fiche() =>
      {'prenom': _prenom.text.trim(), 'nom': _nom.text.trim(), 'email': _email.text.trim()};

  @override
  void initState() {
    super.initState();
    final garde = bind.mainGetLocalOption(key: 'cdip-identite');
    try {
      final Map<String, dynamic> lu =
          jsonDecode(garde.isNotEmpty ? garde : bind.mainGetCommonSync(key: 'cdip-identite'));
      _prenom.text = '${lu['prenom'] ?? ''}';
      _nom.text = '${lu['nom'] ?? ''}';
      _email.text = '${lu['email'] ?? ''}';
    } catch (_) {}
    _saisie = garde.isEmpty;
    // à chaque lancement : signale l'heure de la demande, avec les coordonnées si elles sont déjà validées
    _cdipEnvoyer(_saisie ? {'prenom': '', 'nom': '', 'email': ''} : _fiche());

    imcomingOnlyHomeSize = _cdipTaille;
    void dimensionner() => windowManager.setSize(getIncomingOnlyHomeSize());
    WidgetsBinding.instance.addPostFrameCallback((_) => dimensionner());
    // une seconde fois : au démarrage, RustDesk fixe la taille de la fenêtre à peu près au même moment
    Future.delayed(const Duration(seconds: 1), dimensionner);
    _minuterie = Timer.periodic(const Duration(seconds: 1), (_) => _lireEtat());
  }

  Future<void> _lireEtat() async {
    try {
      final statut = jsonDecode(await bind.mainGetConnectStatus());
      final n = statut['status_num'] as int;
      stateGlobal.videoConnCount.value = (statut['video_conn_count'] ?? 0) as int;
      if (mounted && n != _etat) setState(() => _etat = n);
    } catch (_) {}
  }

  @override
  void dispose() {
    _minuterie?.cancel();
    _prenom.dispose();
    _nom.dispose();
    _email.dispose();
    super.dispose();
  }

  void _valider() {
    if (_prenom.text.trim().isEmpty || _nom.text.trim().isEmpty) {
      setState(() => _manque = true);
      return;
    }
    final qui = _fiche();
    bind.mainSetLocalOption(key: 'cdip-identite', value: jsonEncode(qui));
    setState(() => _saisie = false);
    _cdipEnvoyer(qui);
  }

  Widget _texte(String t, {double taille = 15, Color couleur = _cdipGris, FontWeight? graisse}) =>
      Text(t, style: TextStyle(fontSize: taille, height: 1.45, color: couleur, fontWeight: graisse));

  Widget _titre(String t) => _texte(t, taille: 23, couleur: _cdipEncre, graisse: FontWeight.w600);

  Widget _champ(String libelle, TextEditingController c) {
    OutlineInputBorder bord(Color couleur) => OutlineInputBorder(
        borderRadius: BorderRadius.circular(8), borderSide: BorderSide(color: couleur, width: 1.5));
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        _texte(libelle, taille: 13.5, couleur: _cdipEncre, graisse: FontWeight.w600),
        const SizedBox(height: 4),
        TextField(
          controller: c,
          onSubmitted: (_) => _valider(),
          style: const TextStyle(fontSize: 16, color: _cdipEncre),
          decoration: InputDecoration(
            isDense: true,
            filled: true,
            fillColor: Colors.white,
            contentPadding: const EdgeInsets.symmetric(horizontal: 13, vertical: 13),
            enabledBorder: bord(_cdipTrait),
            focusedBorder: bord(_cdipVert),
          ),
        ),
      ]),
    );
  }

  List<Widget> _formulaire() => [
        _titre('Bonjour !'),
        const SizedBox(height: 6),
        _texte('Vérifiez vos coordonnées : elles nous permettent de vous reconnaître.'),
        const SizedBox(height: 16),
        _champ('Prénom', _prenom),
        _champ('Nom', _nom),
        _champ('Adresse e-mail', _email),
        if (_manque) _texte('Indiquez au moins votre prénom et votre nom.', taille: 13.5, couleur: Colors.red),
        const SizedBox(height: 6),
        SizedBox(
          height: 46,
          child: ElevatedButton(
            onPressed: _valider,
            style: ElevatedButton.styleFrom(
                backgroundColor: _cdipVert,
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8))),
            child: const Text('Continuer', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w600)),
          ),
        ),
        Center(
          child: TextButton(
            onPressed: () => setState(() => _saisie = false),
            child: const Text('Plus tard',
                style: TextStyle(fontSize: 14, color: _cdipEncre, decoration: TextDecoration.underline)),
          ),
        ),
      ];

  List<Widget> _attente() {
    final arrete = Get.find<RxBool>(tag: 'stop-service');
    return [
      _titre('Nous pouvons vous aider'),
      const SizedBox(height: 6),
      _texte('Au téléphone, donnez ce numéro à votre conseiller.'),
      const SizedBox(height: 18),
      Container(
        padding: const EdgeInsets.symmetric(vertical: 18, horizontal: 10),
        decoration: BoxDecoration(color: const Color(0xFFE9F6F6), borderRadius: BorderRadius.circular(12)),
        child: Column(children: [
          _texte('Votre numéro d’assistance', taille: 14, couleur: _cdipEncre),
          ValueListenableBuilder<TextEditingValue>(
            valueListenable: gFFI.serverModel.serverId,
            builder: (context, numero, _) => FittedBox(
              child: SelectableText(numero.text,
                  style: const TextStyle(fontSize: 38, fontWeight: FontWeight.w600, color: _cdipEncre)),
            ),
          ),
        ]),
      ),
      const SizedBox(height: 18),
      Obx(() => Row(children: [
            Container(
              width: 11,
              height: 11,
              decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: !arrete.value && _etat == 1 ? _cdipTurquoise : Colors.orange),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: arrete.value
                  ? InkWell(
                      onTap: () => start_service(true),
                      child: _texte('Assistance arrêtée : cliquez ici pour la relancer',
                          couleur: _cdipEncre, graisse: FontWeight.w600))
                  : _texte(
                      _etat == 1
                          ? 'Prêt, en attente du conseiller'
                          : (_etat == 0 ? 'Connexion en cours…' : 'Pas de liaison : vérifiez votre accès Internet'),
                      couleur: _cdipEncre,
                      graisse: FontWeight.w600),
            ),
          ])),
      const SizedBox(height: 14),
      _texte('Quand il vous le demandera, cliquez sur « Accepter ». '
          'Personne ne peut voir votre écran sans votre accord.'),
      const SizedBox(height: 18),
      SizedBox(
        height: 46,
        child: OutlinedButton(
          onPressed: () {
            SystemNavigator.pop();
            exit(0);
          },
          style: OutlinedButton.styleFrom(
              foregroundColor: _cdipEncre,
              side: const BorderSide(color: _cdipTrait, width: 1.5),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8))),
          child: const Text('Quitter', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w600)),
        ),
      ),
    ];
  }

  @override
  Widget build(BuildContext context) {
    return Theme(
      data: ThemeData.light(),
      child: Material(
        color: Colors.white,
        child: SizedBox.expand(
          child: Column(children: [
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(32, 22, 32, 8),
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  Align(
                    alignment: Alignment.centerLeft,
                    child: Image.asset('assets/cdip_logo.png', height: 40, filterQuality: FilterQuality.medium),
                  ),
                  const SizedBox(height: 16),
                  if (widget.erreur.isNotEmpty) _texte(widget.erreur, taille: 13.5, couleur: Colors.red),
                  ...(_saisie ? _formulaire() : _attente()),
                ]),
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
              child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                InkWell(
                  onTap: () => launchUrl(Uri.parse('https://rustdesk.com')),
                  child: _texte('Utilise la technologie RustDesk', taille: 11, couleur: const Color(0xFF7B8193)),
                ),
                _texte('Version CDIP_VERSION', taille: 11, couleur: const Color(0xFF7B8193)),
              ]),
            ),
          ]),
        ),
      ),
    );
  }
}
'''


def corriger_identite(racine: pathlib.Path, hote: str) -> None:
    ffi = racine / "src/flutter_ffi.rs"
    s = lire(ffi)
    repere = "pub fn main_get_common_sync(key: String) -> SyncReturn<String> {\n"
    s = remplacer_exactement(
        s, repere,
        RUST_IDENTITE.lstrip("\n") + "\n" + repere
        + "    #[cfg(target_os = \"windows\")]\n"
        + "    if key == \"cdip-identite\" {\n        return SyncReturn(cdip_identite());\n    }\n",
        "lecture du registre (flutter_ffi.rs)")
    repere = "pub fn main_get_common(key: String) -> String {\n"
    s = remplacer_exactement(
        s, repere,
        RUST_SIGNATURE.lstrip("\n") + "\n" + repere
        + "    #[cfg(target_os = \"windows\")]\n"
        + "    if let Some(texte) = key.strip_prefix(\"cdip-signature:\") {\n"
        + "        return cdip_signature::signer(texte);\n    }\n",
        "signature des coordonnées (flutter_ffi.rs)")
    ecrire(ffi, s)


def corriger_ecran(racine: pathlib.Path, hote: str, version: str) -> None:
    """En réception seule sous Windows, l'écran d'accueil de RustDesk est remplacé par celui du CDIP."""
    page = racine / "flutter/lib/desktop/pages/desktop_home_page.dart"
    s = lire(page)
    s = remplacer_exactement(
        s, "    final isIncomingOnly = bind.isIncomingOnly();\n    return _buildBlock(\n",
        "    final isIncomingOnly = bind.isIncomingOnly();\n"
        "    if (isWindows && isIncomingOnly) {\n"
        "      return _buildBlock(child: CdipAccueil(erreur: systemError));\n"
        "    }\n"
        "    return _buildBlock(\n", "écran d'accueil (desktop_home_page.dart)")
    ecrire(page, s + "\n" + DART_IDENTITE.replace("CDIP_HOTE", hote.split(":")[0]).replace("CDIP_VERSION", version))

    # barre de titre : logo CDIP et nom de l'application
    onglets = racine / "flutter/lib/desktop/pages/desktop_tab_page.dart"
    s = lire(onglets)
    s = remplacer_exactement(
        s, "              controller: tabController,\n              tail: Offstage(\n",
        "              controller: tabController,\n              showTitle: bind.isIncomingOnly(),\n"
        "              tail: Offstage(\n", "titre de la fenêtre (desktop_tab_page.dart)")
    ecrire(onglets, s)
    barre = racine / "flutter/lib/desktop/widgets/tabbar_widget.dart"
    s = lire(barre)
    s = remplacer_exactement(
        s, "child: loadIcon(16),",
        "child: bind.isIncomingOnly()\n"
        "                              ? Image.asset('assets/cdip_logo.png', height: 11)\n"
        "                              : loadIcon(16),", "logo de la barre de titre (tabbar_widget.dart)")
    s, n = re.subn(r'child: const Text\(\s*"RustDesk",\s*style: TextStyle\(fontSize: 13\),\s*\)',
                   'child: Text(\n                              bind.mainGetAppNameSync(),\n'
                   '                              style: const TextStyle(fontSize: 13),\n                            )', s)
    assert n == 1, "nom de la barre de titre introuvable (tabbar_widget.dart)"
    ecrire(barre, s)


def corriger_fichiers(racine: pathlib.Path, version: str) -> None:
    """Fichiers échangés par la connexion de prise en main, déjà acceptée : pas de seconde demande à l'écran du client.

    Seulement pour une prise en main autorisée, et tant que la permission « fichiers » n'est pas retirée par la personne
    devant le PC. La version est annoncée à l'aide, qui sait ainsi si l'échange de fichiers est possible.
    """
    connexion = racine / "src/server/connection.rs"
    s = lire(connexion)
    s = remplacer_exactement(
        s, "                    let mut handle_fa = self.file_transfer.is_some();\n",
        "                    let mut handle_fa = self.file_transfer.is_some()\n"
        "                        || (cfg!(windows) && self.file && self.is_authed_remote_conn());\n",
        "fichiers pendant la prise en main (connection.rs)")
    s = remplacer_exactement(
        s, "            platform_additions.insert(\"support_view_camera\".into(), json!(true));\n",
        "            platform_additions.insert(\"support_view_camera\".into(), json!(true));\n"
        "            platform_additions.insert(\"cdip_version\".into(), json!(\"%s\"));\n" % version,
        "version annoncée (connection.rs)")
    ecrire(connexion, s)


def corriger_proprietes(racine: pathlib.Path, nom: str) -> None:
    """Nom affiché par Windows dans les propriétés du fichier et ses avertissements (le copyright reste)."""
    for chemin, paires in (
        ("flutter/windows/runner/Runner.rc", (
            ('"FileDescription", "RustDesk Remote Desktop"', '"FileDescription", "%s"'),
            ('"ProductName", "RustDesk"', '"ProductName", "%s"'))),
        ("libs/portable/Cargo.toml", (
            ('FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "%s"'),
            ('ProductName = "RustDesk"', 'ProductName = "%s"'))),
    ):
        fichier = racine / chemin
        s = lire(fichier)
        for avant, apres in paires:
            s = remplacer_exactement(s, avant, apres % nom, "propriétés du fichier (%s)" % chemin)
        ecrire(fichier, s)


def corriger_reception_seule(racine: pathlib.Path) -> None:
    config = racine / "libs/hbb_common/src/config.rs"
    s = lire(config)
    s = remplacer_exactement(
        s, "    pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = Default::default();\n",
        "    pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([\n"
        "        (\"conn-type\".to_string(), \"incoming\".to_string()),\n"
        "    ]));\n", "réception seule (config.rs)")
    ecrire(config, s)


def main() -> None:
    racine = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    hote = os.environ["RD_HOST"].strip()
    cle = os.environ["RD_KEY"].strip()
    nom = os.environ.get("APP_LABEL", "Assistance CDIP").strip()
    assert re.fullmatch(r"[A-Za-z0-9.-]+(:[0-9]{1,5})?", hote), "RD_HOST invalide"
    assert re.fullmatch(r"[A-Za-z0-9+/]{43}=", cle), "RD_KEY invalide (clé ed25519 en base64, 44 caractères)"
    assert re.fullmatch(r"[A-Za-z0-9 ]{3,30}", nom), "APP_LABEL invalide"
    version = os.environ.get("APP_VERSION", "essai").strip()
    assert re.fullmatch(r"[A-Za-z0-9.]{1,12}", version), "APP_VERSION invalide"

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
    corriger_reception_seule(racine)
    corriger_identite(racine, hote)
    corriger_ecran(racine, hote, version)
    corriger_fichiers(racine, version)
    corriger_proprietes(racine, nom)

    from PIL import Image
    logo = Image.open(pathlib.Path(__file__).resolve().parent / "icone/logo-cdip.png").convert("RGBA")
    cote = max(logo.size)
    carre = Image.new("RGBA", (cote, cote), (255, 255, 255, 255))
    carre.alpha_composite(logo, ((cote - logo.width) // 2, (cote - logo.height) // 2))
    for icone in ("res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"):
        assert (racine / icone).is_file(), "icône introuvable : " + icone
        carre.save(racine / icone, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    # logo de l'écran d'accueil et de la barre de titre
    logo.resize((600, round(600 * logo.height / logo.width)), Image.LANCZOS).save(racine / "flutter/assets/cdip_logo.png")

    print("modifications Windows appliquées : serveur, clé, nom « %s », acceptation par clic, icônes" % nom)


if __name__ == "__main__":
    main()
