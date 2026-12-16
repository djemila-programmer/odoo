# Guide d'installation — SAF MANAGEMENT (Windows, Odoo 19)

## 1. Prérequis
- Odoo **19.0** déjà installé (installeur Windows officiel ou depuis les sources) et son PostgreSQL.
- Le service PostgreSQL doit être démarré.
- `wkhtmltopdf` (inclus dans l'installeur Odoo Windows) pour l'export PDF.
- Aucun droit particulier sur votre base existante : l'installation crée une **nouvelle base `saf_management`**.

## 2. Procédure
1. Copiez le dossier `SAF_MANAGEMENT` sur le disque.
2. `scripts\00_detecter_environnement.bat` — vérifie et affiche :
   version d'Odoo, chemin d'installation, fichier `odoo.conf`, port du serveur, état de PostgreSQL, `addons_path` actuel.
   Le détail est enregistré dans `config\rapport_environnement.txt`. Si la détection échoue, copiez
   `config\chemins_manuels.bat.example` en `config\chemins_manuels.bat` et saisissez vos chemins.
3. `scripts\01_installer.bat` :
   - génère `config\saf_odoo.conf` = copie de votre `odoo.conf` + chemin `...\SAF_MANAGEMENT\addons` ajouté à `addons_path` (votre fichier d'origine n'est **pas** modifié) ;
   - installe le module dans la base `saf_management` (création si absente) ;
   - propose d'installer les **données de démonstration fictives** (toutes préfixées `[DEMO]`).
4. `scripts\02_lancer_saf.bat` — démarre Odoo avec cette configuration et ouvre le navigateur sur
   `http://localhost:<http_port>` (le port est lu dans **votre** `odoo.conf`, 8069 par défaut).
5. Connexion : identifiants de votre base (en base neuve : `admin` / mot de passe défini à la création ;
   en base de démo créée par Odoo en ligne de commande : `admin` / `admin`).

## 3. Mises à jour et tests
- `scripts\03_mettre_a_jour_module.bat` : applique une nouvelle version du module (`-u saf_management`).
- `scripts\04_lancer_tests.bat` : exécute les tests automatisés dans la base dédiée `saf_management_test`.

## 4. Garanties de sécurité
- Aucune commande de suppression de base (`dropdb`, `--drop`) n'est utilisée.
- Votre `odoo.conf` et votre installation Odoo ne sont pas modifiés.
- Pour désinstaller : Applications → SAF Management → Désinstaller (la base reste), ou supprimer la base `saf_management` manuellement si vous le souhaitez.

## 5. Dépannage
| Symptôme | Cause probable | Action |
|---|---|---|
| « odoo-bin introuvable » | Installation hors des dossiers habituels | Renseigner `config\chemins_manuels.bat` |
| Avertissement « version différente de 19 » | Mauvaise version d'Odoo | Le module vise Odoo 19.0 uniquement |
| `connection refused` | PostgreSQL arrêté | Démarrer le service PostgreSQL |
| PDF vide ou erreur | `wkhtmltopdf` absent | Installer wkhtmltopdf (version 0.12.6) |
| Le module n'apparaît pas | `addons_path` non pris en compte | Vérifier `config\saf_odoo.conf` puis Applications → Mettre à jour la liste des applications |
