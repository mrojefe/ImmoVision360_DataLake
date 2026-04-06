# Guide 07 : Aller Vite (Performance)

Quand on débute, on a des petits tableaux de 10 lignes. Mais dans la vraie vie, on a parfois 1 million de lignes. 

## 1. Le problème du CSV
Le format CSV est facile à lire pour un humain, mais lent pour un ordinateur. C'est comme lire un livre mot par mot.

## 2. La solution : Le format Parquet
Le format **Parquet** est une invention géniale. Il compresse les données et permet à l'ordinateur de lire uniquement ce dont il a besoin. C'est 10 fois plus rapide et prend 10 fois moins de place.

## 3. Ne faites pas de boucles !
En Python, si vous voulez multiplier tous les prix par 2, ne faites pas une boucle `for`. Utilisez les fonctions de **Pandas**. C'est comme si vous donniez l'ordre à 1000 ouvriers en même temps plutôt que de le dire à un seul ouvrier 1000 fois de suite.

## Ce qu'il faut retenir
Un Data Scientist senior sait que le temps, c'est de l'argent. Il choisit les bons formats (Parquet) et les bonnes méthodes (Pandas) pour que ses programmes soient ultra-rapides.
