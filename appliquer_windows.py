#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 CDIP
"""
Assistance CDIP pour Windows : modifications appliquées aux sources de RustDesk (AGPL-3.0).

    RD_HOST=<hote> RD_KEY=<cle publique> python appliquer_windows.py [dossier-des-sources]

Ne reprend de appliquer.py (Android) que ce qui vaut aussi pour un ordinateur : serveur, clé publique, nom, curseur
distant, et aucune demande de mot de passe (la personne devant le PC accepte la demande par un clic). Les écrans
Android ne sont pas touchés. L'icône devient le logo CDIP (Pillow requis).

En plus : l'application ne sert qu'à RECEVOIR de l'aide (pas de prise de main sur un autre appareil), et elle propose au
client ses nom, prénom et adresse e-mail, repris de la base de registre des logiciels CDIP ; il les valide (ou corrige),
ils sont envoyés au serveur d'assistance (https://<RD_HOST>/identite-pc) pour que l'aide reconnaisse la bonne personne.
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

DART_IDENTITE = r'''
// --- Assistance CDIP : coordonnées proposées au premier lancement, envoyées au serveur d'assistance ------------------
/// Formulaire ouvert : la fenêtre, minuscule en réception seule, est agrandie et ne doit pas être redimensionnée.
var _cdipFormulaire = false;

Future<bool> _cdipEnvoyer(Map<String, String> qui) async {
  for (var essai = 0; essai < 10; essai++) {
    final id = (await bind.mainGetMyId()).replaceAll(' ', '');
    if (RegExp(r'^[0-9]{6,12}$').hasMatch(id)) {
      final client = HttpClient()..connectionTimeout = const Duration(seconds: 10);
      try {
        final requete = await client.postUrl(Uri.parse('https://CDIP_HOTE/identite-pc'));
        requete.headers.contentType = ContentType('application', 'x-www-form-urlencoded', charset: 'utf-8');
        requete.write(Uri(queryParameters: {...qui, 'id': id}).query);
        final reponse = await requete.close();
        await reponse.drain();
        if (reponse.statusCode == 200) return true;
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

Future<void> cdipCoordonnees() async {
  Map<String, dynamic> lu = {};
  final garde = bind.mainGetLocalOption(key: 'cdip-identite');
  try {
    lu = jsonDecode(garde.isNotEmpty ? garde : bind.mainGetCommonSync(key: 'cdip-identite'));
  } catch (_) {}
  Map<String, String> fiche(String p, String n, String m) => {'prenom': p.trim(), 'nom': n.trim(), 'email': m.trim()};
  if (garde.isNotEmpty) {
    // déjà validées : renvoyées à chaque lancement, sans rien demander
    await _cdipEnvoyer(fiche('${lu['prenom'] ?? ''}', '${lu['nom'] ?? ''}', '${lu['email'] ?? ''}'));
    return;
  }
  final prenom = TextEditingController(text: '${lu['prenom'] ?? ''}');
  final nom = TextEditingController(text: '${lu['nom'] ?? ''}');
  final email = TextEditingController(text: '${lu['email'] ?? ''}');
  var manque = false;
  void agrandir() {
    if (_cdipFormulaire) windowManager.setSize(const Size(460, 480));
  }

  _cdipFormulaire = true;
  agrandir();
  // une seconde fois : au démarrage, RustDesk fixe la taille de la fenêtre à peu près au même moment
  Future.delayed(const Duration(seconds: 1), agrandir);
  final ferme = gFFI.dialogManager.show((setState, close, context) {
    void valider() {
      if (nom.text.trim().isEmpty || prenom.text.trim().isEmpty) {
        setState(() => manque = true);
        return;
      }
      final qui = fiche(prenom.text, nom.text, email.text);
      bind.mainSetLocalOption(key: 'cdip-identite', value: jsonEncode(qui));
      close();
      _cdipEnvoyer(qui);
    }

    Widget champ(String libelle, TextEditingController c) =>
        TextField(controller: c, decoration: InputDecoration(labelText: libelle));

    return CustomAlertDialog(
      title: const Text('Vos coordonnées'),
      content: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Text('Elles permettent au CDIP de vous reconnaître pour vous aider. '
            'Vérifiez-les, corrigez si besoin, puis validez.'),
        champ('Prénom', prenom),
        champ('Nom', nom),
        champ('Adresse e-mail', email),
        if (manque) const Text('Indiquez au moins votre prénom et votre nom.', style: TextStyle(color: Colors.red)),
      ]),
      actions: [
        dialogButton('Plus tard', onPressed: close, isOutline: true),
        dialogButton('Valider', onPressed: valider),
      ],
      onSubmit: valider,
      onCancel: close,
    );
  });
  try {
    await ferme;
  } finally {
    _cdipFormulaire = false;
    if (bind.isIncomingOnly()) windowManager.setSize(getIncomingOnlyHomeSize());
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
    ecrire(ffi, s)

    page = racine / "flutter/lib/desktop/pages/desktop_home_page.dart"
    s = lire(page)
    s = remplacer_exactement(
        s, "    super.initState();\n    _updateTimer = periodic_immediate",
        "    super.initState();\n"
        "    if (isWindows) {\n"
        "      WidgetsBinding.instance.addPostFrameCallback((_) => cdipCoordonnees());\n"
        "    }\n"
        "    _updateTimer = periodic_immediate", "ouverture de la fenêtre (desktop_home_page.dart)")
    s = remplacer_exactement(
        s, "        windowManager.setSize(getIncomingOnlyHomeSize());\n",
        "        if (!_cdipFormulaire) windowManager.setSize(getIncomingOnlyHomeSize());\n",
        "taille de la fenêtre (desktop_home_page.dart)")
    ecrire(page, s + DART_IDENTITE.replace("CDIP_HOTE", hote.split(":")[0]))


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
