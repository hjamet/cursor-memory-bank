---
name: rangement-administratif
description: "Classement et nommage canoniques des documents administratifs transmis par Henri sur Google Drive (dossier racine Administratif, sous-dossier Hellenvilliers SCI pour la SCI Hellenvilliers) et dans administratif/ du coffre : convention stricte « <Organisme émetteur> <Titre du document>.<ext> » sans date dans le titre."
aliases:
  - rangement-administratif
  - admin-filing
---

# 📁 Comment Classer et Nommer les Documents Administratifs sur Google Drive (`rangement-administratif`) ?

Ce skill gouverne **tout classement, déplacement ou renommage de document administratif** transmis, mentionné ou récupéré pour Henri Jamet (factures, devis, justificatifs de paiement, RIB, certificats d'entretien, attestations, contrats, polices d'assurance, relevés bancaires ou fiscaux, courriers officiels) — quelle que soit sa provenance (`Dream_Inbox`, pièce jointe Spark, téléchargement Playwright, fichier déposé en vrac à la racine `Mon Drive/` ou dans `Downloads/`).

> [!IMPORTANT]
> **RÈGLE D'ACTIVATION SYSTÉMATIQUE (`22/12/2026`, directive d'Henri)** :
> Dès qu'Henri transmet ou fait récupérer un document administratif, **toujours le nommer selon la convention ci-dessous et le placer dans le dossier cible exact sur Google Drive** sans jamais le laisser traîner à la racine `Mon Drive/` ni dans un dossier temporaire.

---

## 📂 1. Où Classer Chaque Document sur Google Drive ?

Les chemins et identifiants ci-dessous sont vérifiés en direct sur le Google Drive d'Henri (`remote` Rclone `gdrive:` déjà authentifié en lecture/écriture) :

| Nature du document | Dossier cible sur Google Drive | Chemin Rclone (`gdrive:`) | ID Google Drive |
| :--- | :--- | :--- | :--- |
| **Document administratif personnel / général d'Henri** (impôts, banque, assurances, UNIL, logement, santé, permis, etc.) | `Mon Drive / Administratif` | `gdrive:Administratif` | `136AA83XJdEXmADvyxFbhvNKK9azDjt6_` |
| **Document administratif lié à la SCI Hellenvilliers** (factures travaux, entretien, piscine, chaudière, réseau, vidange, RIB prestataires, contrats eau/énergie/assurance, fiscalité SCI, justificatifs d'avances) | `Mon Drive / Administratif / Hellenvilliers SCI` | `gdrive:Administratif/Hellenvilliers SCI` | `14RcQbUF7WQb5kmVlfhdHmieV1OA0Pk-J` |
| **Appel de fonds SCI Hellenvilliers** *(sous-dossier dédié existant)* | `Mon Drive / Administratif / Hellenvilliers SCI / Appels de Fonds` | `gdrive:Administratif/Hellenvilliers SCI/Appels de Fonds` | `1mTgsx8K-SN4jMJTk8PO_SLiMoyq6Xr7b` |

> [!CAUTION]
> **HOMONYMES À NE JAMAIS CONFONDRE** :
> 1. **`VoiceNotes/administratif`** (`1iqT8bIcDqP87NT7VBFQI3Uwv-86u5qKx`) : dossier miroir synchronisé en sens unique par le plugin Obsidian `Gemini Sync` depuis le dossier local `administratif/` du coffre. **Ne jamais écrire directement dedans sur Google Drive** ; si une copie locale dans le coffre est également nécessaire pour être liée par wikilink `[[administratif/...]]`, la placer dans le dossier local `administratif/` du coffre avec la même convention de nommage.
> 2. **`Administratif` partagé famille** (`0B2YW-VfLHp-gYUVSUUdlaVYxdTA`, hors `Mon Drive` d'Henri, dédié aux archives administratives familiales) : **ne jamais y ranger les documents personnels d'Henri ni les pièces courantes de la SCI**.

---

## 🏷️ 2. Quelle Est la Convention de Nommage Canonique (Zéro Date par Défaut) ?

Conformément à la directive explicite d'Henri du **`22/12/2026`** :

- **Format strict** : **`<Organisme émetteur> <Titre du document>.<ext>`**
  - Commencer **toujours** par le nom clair de l'**organisme émetteur** (entreprise, administration, prestataire, banque, assureur, université).
  - Enchaîner directement avec un **titre clair et descriptif** du document, séparé par des **espaces simples** uniquement (sans underscore `_`, sans tiret cadratin `—` ni préfixe numérique parasite, en conservant l'extension réelle `.pdf`, `.jpeg`, `.jpg`, `.png`, `.csv`).
- **ZÉRO date dans le titre par défaut** : ne **pas** inclure de date (`2026`, `122026`, `2026-12-22`, `22 décembre 2026`) dans le nom de fichier, car elle alourdit la lecture et reste retrouvable via la recherche et les métadonnées Google Drive.
  - *Unique exception anti-collision* : si un fichier portant exactement le même nom existe déjà dans le même dossier pour un document distinct (par exemple une nouvelle facture ou un nouveau relevé annuel du même organisme), ajouter le différenciateur minimal le plus lisible dans le titre (numéro de facture ou référence courte, ex. `Facture produits piscine REF001`).
- **Exemples conformes** :
  - `Prestataire RIB.jpeg` *(dans `gdrive:Administratif/Hellenvilliers SCI`)*
  - `Prestataire Certificat entretien fosse septique.pdf` *(dans `gdrive:Administratif/Hellenvilliers SCI`)*
  - `Fournisseur Facture produits piscine.pdf` *(dans `gdrive:Administratif/Hellenvilliers SCI`)*
  - `Sanitas Police assurance maladie.pdf` *(dans `gdrive:Administratif`)*
  - `UNIL Contrat de travail.pdf` *(dans `gdrive:Administratif`)*
- **Périmètre non destructif** : appliquer cette convention à tous les nouveaux documents et aux fichiers qu'Henri demande de classer ou renommer ; ne jamais lancer de renommage massif rétroactif des archives historiques sans consigne explicite.

---

## 🛠️ 3. Quelle Procédure Exécuter en Conditions Réelles (`rclone`, Fail-Fast) ?

Privilégier `rclone` (remote `gdrive:`, déjà configuré sans fenêtre interactive ; voir [`rclone-drive`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/rclone-drive/SKILL.md)), ou le CLI `gdrive` en alternative si nécessaire :

1. **Contrôler d'abord l'absence de doublon** dans le dossier cible :
   ```powershell
   rclone lsf "gdrive:Administratif/Hellenvilliers SCI"
   ```
2. **Téléverser un fichier local en le nommant directement au bon endroit** (ne jamais laisser un justificatif uniquement dans `Downloads/`) :
   ```powershell
   rclone copyto "<chemin_local>" "gdrive:Administratif/<Organisme> <Titre>.<ext>"
   # Pour la SCI Hellenvilliers :
   rclone copyto "<chemin_local>" "gdrive:Administratif/Hellenvilliers SCI/<Organisme> <Titre>.<ext>"
   ```
3. **Déplacer et renommer un fichier déjà présent sur Google Drive** (par exemple déposé à la racine `Mon Drive/` ou déjà dans `Hellenvilliers SCI/` sous un nom brut) :
   ```powershell
   rclone moveto "gdrive:<ancien_chemin>" "gdrive:Administratif/Hellenvilliers SCI/<Organisme> <Titre>.<ext>"
   ```
   *(Garde-fou partage : si le fichier source se trouve dans un dossier partagé tiers dont le déplacement retirerait l'accès à d'autres personnes, utiliser `rclone copyto` au lieu de `moveto`.)*
4. **Vérification post-opération obligatoire (`Fail-Fast`)** : confirmer la présence exacte et la taille non nulle du fichier à son emplacement final :
   ```powershell
   rclone lsjson "gdrive:Administratif/Hellenvilliers SCI/<Organisme> <Titre>.<ext>"
   ```
5. **Copie locale optionnelle dans le coffre Obsidian** : uniquement lorsque le document doit aussi être lié dans une note Obsidian (`[[administratif/...]]`), enregistrer la copie locale dans `administratif/` avec exactement le même nom `<Organisme> <Titre>.<ext>`.
