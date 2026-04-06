# Guide 01 : Architecture du Projet Réel

Bienvenue dans le premier guide pédagogique. Pour votre projet professionnel **ImmoVision 360**, nous utilisons une structure de dossiers très précise.

## 1. La structure du dossier `data/`
C'est ici que sont rangées les données du vrai projet. Vous y trouverez le dossier :
*   `/data/raw/` : C'est le "Bronze" (les données brutes).
    *   `/tabular/` : Les fichiers CSV (listings, reviews).
    *   `/images/` : Les photos des appartements.
    *   `/texts/` : Les commentaires groupés.

## 2. La structure du dossier `src/`
C'est ici que nous mettons le code "propre" du projet. 
Par exemple, le fichier [01_lecture_donnees.py](../src/01_lecture_donnees.py) est conçu pour lire les données du dossier officiel `data/raw/`.

## 3. Pourquoi une structure si stricte ?
Dans un cadre professionnel, si vous changez le nom d'un dossier, tous les programmes de vos collègues risquent de s'arrêter de fonctionner. C'est pour cela que nous ne touchons jamais à la structure du projet réel.

## 4. Où faire mes exercices ?
Pour ne pas risquer de casser le projet réel, vous ferez tous vos tests dans le dossier **`learn/practice_data/`**.

## Ce qu'il faut retenir
Le projet réel a sa propre vie. Votre dossier d'apprentissage est votre "bac à sable" pour apprendre sans risque.
