# Guide 06 : Ranger son Code (L'Objet)

Au début, on écrit tout dans un seul fichier. Ça devient vite un "plat de spaghettis" : tout est emmêlé et si on tire sur un fil, tout s'écroule.

## 1. Qu'est-ce que la modularité ?
C'est diviser son code en petits morceaux indépendants. Un morceau pour lire les fichiers, un morceau pour nettoyer, un morceau pour l'IA.

## 2. C'est quoi un "Objet" (OOP) ?
Imaginez une voiture. Elle a des caractéristiques (couleur, moteur) et elle sait faire des actions (rouler, freiner).
En programmation, on peut créer un "objet" `Nettoyeur` qui a des caractéristiques et qui sait faire l'action `nettoyer_donnees()`.

## 3. Pourquoi faire ça ?
Si vous avez 10 fichiers à nettoyer, vous n'écrivez pas 10 fois le code. Vous utilisez votre objet `Nettoyeur` 10 fois. C'est plus propre et plus rapide.

## Ce qu'il faut retenir
Passer du script simple à l'organisation par "objets" est ce qui sépare le débutant du professionnel. C'est apprendre à construire des outils réutilisables.
