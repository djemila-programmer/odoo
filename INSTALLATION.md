# Installation

Voir **docs/GUIDE_INSTALLATION.md** (procédure complète Windows avec scripts) .

Résumé :
1. `scripts\00_detecter_environnement.bat` — détecte Odoo 19, PostgreSQL, port, chemins.
2. `scripts\01_installer.bat` — génère `config\saf_odoo.conf` et installe le module dans la base `saf_management`.
3. `scripts\02_lancer_saf.bat` — démarre Odoo et ouvre le navigateur.

Installation manuelle (toutes plateformes) :
```
python odoo-bin -c odoo.conf --addons-path=<vos addons>,<ce dossier>/addons -d saf_management -i saf_management [--with-demo]
```
Prérequis : Odoo 19.0, PostgreSQL, wkhtmltopdf 0.12.6 (PDF), `pip install -r requirements.txt`.
