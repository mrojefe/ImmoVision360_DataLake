# Guide 11 : Analyse des Scripts Professionnels

Dans votre dossier `scripts/`, il y a déjà des programmes complexes qui ont été exécutés pour préparer le projet. Pour un débutant, ils peuvent sembler impressionnants, mais ils utilisent les mêmes bases que nous avons vues.

## 1. L'Ingestion des Images (`01_ingestion_images.py`)
Ce script a une mission : aller chercher les photos des appartements sur Internet.
*   **Idempotence** : C'est un mot compliqué pour dire que le robot vérifie si l'image est déjà là avant de la télécharger. Ça évite de refaire le travail deux fois.
*   **Logging** : Le script écrit un "journal de bord" dans le dossier `logs/` pour nous dire s'il a réussi ou s'il y a eu des erreurs (comme un lien mort).
*   **Traitement** : Il redimensionne toutes les images à la même taille (320x320) pour que l'IA puisse les analyser plus facilement plus tard.

## 2. L'Ingestion des Textes (`02_ingestion_textes.py`)
Ce script s'occupe des avis des clients.
*   **Groupage** : Il rassemble tous les petits commentaires qui concernent le même appartement dans un seul fichier texte.
*   **Nettoyage** : Il enlève les caractères bizarres ou les codes HTML pour ne garder que le texte pur.

## 3. Le Contrôle Qualité (`03_sanity_check.py`)
C'est le script "inspecteur". Il vérifie que :
*   Chaque annonce dans le tableau a bien sa photo.
*   Chaque annonce a bien ses commentaires.
*   Il génère un rapport final (`sanity_check_report.txt`).

## Pourquoi ces scripts sont dans `scripts/` et pas dans `src/` ?
*   **scripts/** : Contient des outils qu'on lance une seule fois ou manuellement pour préparer le terrain.
*   **src/** : Contient le code "noble", celui qui sera utilisé tout au long du projet par d'autres programmes.

## Ce qu'il faut retenir
Même si vous ne savez pas encore écrire ces scripts de 500 lignes, vous pouvez comprendre leur **logique**. Un Data Scientist Senior passe beaucoup de temps à construire ces outils de préparation pour s'assurer que la donnée est parfaite avant de commencer l'IA.
