---
name: rclone-drive
description: "Accès, recherche et téléchargement de fichiers sur Google Drive 30 To via Rclone."
---
# Skill Rclone Google Drive (`rclone-drive`)

Ce skill permet d'accéder, rechercher, lire et télécharger à la demande des fichiers stockés sur le Google Drive de 30 To via le CLI Rclone.

## Remote configuré
- Nom du remote : `gdrive`
- Portée (scope) : `drive` (lecture et écriture)

## Commandes principales

### 1. Rechercher des fichiers
Pour rechercher un fichier ou dossier par motif/nom :
```bash
rclone lsjson gdrive: --include "*query*"
```

### 2. Lire le contenu d'un fichier en flux (stream)
Pour lire directement le texte d'un fichier sans le télécharger sur disque :
```bash
rclone cat gdrive:"path/file.txt"
```

### 3. Télécharger un fichier unique
Pour copier un fichier spécifique vers le système local :
```bash
rclone copyto gdrive:"path/file.pdf" "./local_file.pdf"
```

### 4. Lister le contenu d'un dossier
```bash
rclone lsf gdrive:"path/to/folder"
```

### 5. Partager un document produit par Antigravity pour validation mobile (`Documents à Valider`)
Pour déposer ou mettre à jour en place un livrable visuel destiné à être vérifié par Henri sur son téléphone via Gemini (CV, PDF compilé, rapport, synopsis, diapositives, figure), utiliser prioritairement `_agents/scripts-for-skills/gdoc_companion_cli.py` (OAuth GCP SlideFlow direct sans `client_id` partagé Rclone, upload résumable Drive v3 avec vérification MD5/taille et retour direct de `webViewLink`) :
```powershell
python "_agents\scripts-for-skills\gdoc_companion_cli.py" publish-review --file "<chemin_local>" --name "<Nom Clair>.<ext>"
python "_agents\scripts-for-skills\gdoc_companion_cli.py" list-review
python "_agents\scripts-for-skills\gdoc_companion_cli.py" remove-review --name "<Nom Clair>.<ext>"
```
