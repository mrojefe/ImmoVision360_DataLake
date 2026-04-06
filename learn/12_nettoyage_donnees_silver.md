# Guide 12 : Le Nettoyage (Passage en Couche Silver)

Maintenant que vous savez lire des données, vous allez apprendre à les **nettoyer**. Dans le monde réel, les données sont rarement parfaites.

## 1. Pourquoi nettoyer ?
Imaginons qu'une annonce immobilière indique un prix de 0€. C'est évidemment une erreur. Si vous gardez cette ligne, vos moyennes de prix seront fausses.

## 2. Les opérations de nettoyage courantes
*   **Supprimer les doublons** : Parfois, une annonce est enregistrée deux fois par erreur.
*   **Gérer les valeurs manquantes** : Que faire si on n'a pas la surface de l'appartement ? On peut supprimer la ligne ou mettre une valeur moyenne.
*   **Filtrer les erreurs** : Supprimer les prix négatifs ou nuls.

## 3. Comment faire avec Pandas ?
Nous utilisons des fonctions simples :
*   `df.drop_duplicates()` : Supprime les lignes identiques.
*   `df[df['price'] > 0]` : Garde uniquement les lignes où le prix est supérieur à zéro.

## 4. La Couche Silver
Une fois le nettoyage terminé, on enregistre le résultat dans un nouveau dossier : `data/silver/`. C'est notre zone de données "propres".

## Ce qu'il faut retenir
Le nettoyage est l'étape où vous assurez la **qualité** de votre travail. Un bon Data Scientist passe 80% de son temps à nettoyer ses données.
