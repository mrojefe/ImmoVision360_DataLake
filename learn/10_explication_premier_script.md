# Guide 10 : Analyser votre premier script d'exercice

Voyons ensemble comment Python lit vos données d'exercice situées dans `learn/practice_data/`.

## 1. Importer des outils (`import`)
```python
import pandas as pd
```
Ici, on dit à Python : "Va chercher la boîte à outils appelée **Pandas**".

## 2. Lire le fichier d'exercice (`read_csv`)
Pour vos exercices, vous donnerez l'adresse suivante à Python :
```python
# Adresse de votre fichier d'entraînement
chemin_exercice = "learn/practice_data/listings_practice.csv"
listings = pd.read_csv(chemin_exercice)
```

## 3. Pourquoi ne pas toucher aux vraies données ?
En tant que débutant, il est normal de faire des erreurs. En travaillant dans le dossier `learn/`, vous pouvez tout casser sans que cela n'affecte le vrai projet **ImmoVision 360** situé dans `data/raw/`.

## Ce qu'il faut retenir
Lire une donnée est la première étape. Pour apprendre, on utilise toujours des données d'exercice avant de passer aux données de production du vrai projet.
