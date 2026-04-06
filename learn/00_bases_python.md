# Guide 00 : Les Bases de la Programmation (Python)

Si vous n'avez jamais écrit une ligne de code, ce guide est fait pour vous. La programmation, c'est simplement donner une suite d'instructions à un ordinateur pour qu'il fasse un travail à votre place.

## 1. Qu'est-ce que Python ?
Python est le langage le plus utilisé en Data Science. Il est populaire parce qu'il ressemble beaucoup à l'anglais et qu'il est facile à lire.

## 2. Les concepts clés

### Les Variables (Les Boîtes)
Une variable est comme une boîte dans laquelle on range une information.
```python
# On range le chiffre 25 dans une boîte appelée "age"
age = 25

# On range un texte dans une boîte appelée "nom"
nom = "Alice"
```

### Les Listes (Les Tiroirs)
Parfois, on veut ranger plusieurs choses ensemble.
```python
# Une liste de quartiers de Paris
quartiers = ["Le Marais", "Montmartre", "Bastille"]
```

### Les Fonctions (Les Recettes)
Une fonction est un petit programme qui fait une tâche précise. On lui donne quelque chose, et elle nous rend un résultat.
```python
# Exemple : une fonction qui calcule un prix avec taxe
def calculer_total(prix):
    return prix * 1.2

total = calculer_total(100) # Résultat : 120
```

### Les Bibliothèques (La Boîte à Outils)
Au lieu de tout coder soi-même, on utilise des outils créés par d'autres.
*   **Pandas** : Pour manipuler des tableaux de données (comme Excel).
*   **Requests** : Pour aller chercher des informations sur Internet.

## 3. Comment lire du code ?
Quand vous voyez un fichier `.py`, lisez-le de haut en bas. 
*   Les lignes commençant par `#` sont des **commentaires**. Elles sont là pour expliquer le code aux humains, l'ordinateur les ignore.

## Ce qu'il faut retenir
Apprendre à coder, c'est comme apprendre une langue étrangère. Au début, on fait des fautes, mais avec de la pratique, on finit par "penser" en Python. Ne paniquez pas si vous ne comprenez pas tout tout de suite !
