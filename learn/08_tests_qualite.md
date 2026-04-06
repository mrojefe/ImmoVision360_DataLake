# Guide 08 : Vérifier son Travail (Qualité)

En tant que débutant, on est content quand le code "marche" (quand il n'y a pas d'erreur rouge). Mais est-ce que le résultat est juste ?

## 1. Pourquoi tester ?
Imaginez que votre script supprime par erreur tous les appartements dont le prix est supérieur à 1 million d'euros. Le programme ne va pas s'arrêter, il va juste vous donner un résultat faux.

## 2. Les Tests Unitaires
C'est écrire un petit script qui vérifie une seule fonction.
*   "Si je donne 100€ à ma fonction de calcul de taxe, est-ce qu'elle me rend bien 120€ ?"
*   Si elle rend 150€, le test échoue et vous savez qu'il y a un bug.

## 3. La Qualité des Données
C'est vérifier que vos données n'ont pas de valeurs absurdes :
*   Un prix négatif.
*   Une surface de 0 m².
*   Une date en l'an 3000.

## Ce qu'il faut retenir
Ne faites jamais confiance à votre code du premier coup. Un pro passe 30% de son temps à coder et 70% à vérifier que tout est exact.
