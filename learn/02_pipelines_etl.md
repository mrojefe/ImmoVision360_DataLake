# Guide 02 : L'ETL (L'Usine à Données)

L'ETL est un mot barbare pour désigner un concept très simple. C'est le chemin que prend la donnée pour aller de sa source à notre Data Lake.

## 1. Que veut dire E-T-L ?

### E comme EXTRAIRE (Aller chercher)
C'est comme aller faire les courses. On va chercher les données là où elles sont : sur un site web, dans un fichier CSV ou sur une application.

### T comme TRANSFORMER (Cuisiner)
C'est l'étape la plus importante. La donnée brute est souvent "indigeste". 
*   On enlève ce qui ne sert à rien.
*   On change le format (ex: transformer "500k" en "500000").
*   On traduit les termes.

### L comme LOAD (Ranger/Charger)
On range nos courses cuisinées dans le bon placard (notre dossier Silver ou Gold).

## 2. Pourquoi automatiser ça ?
Imaginez que vous deviez nettoyer 1000 lignes de texte tous les matins à la main. C'est long et ennuyeux.
En écrivant un script Python (votre "robot"), il fera ce travail en 2 secondes tous les matins sans jamais se tromper.

## 3. Exemple concret
1.  **E** : On lit le fichier `listings.csv` qui contient des prix immobiliers.
2.  **T** : On s'aperçoit qu'il y a des prix à 0€ (des erreurs). On les supprime.
3.  **L** : On enregistre le nouveau fichier propre dans le dossier `data/silver/`.

## Ce qu'il faut retenir
L'ETL, c'est construire un robot qui nettoie et range vos données à votre place. C'est la base de tout projet professionnel.
