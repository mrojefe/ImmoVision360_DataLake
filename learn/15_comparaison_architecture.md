# Guide 15 : Data Lake vs Data Warehouse (Comparaison)

Pour réussir votre projet ImmoVision 360, vous devez comprendre pourquoi nous utilisons deux structures de stockage différentes.

## 1. Le Data Lake (Notre dossier )
Le Data Lake est conçu pour stocker **tout type de données**, qu'elles soient structurées (CSV), semi-structurées (JSON) ou non-structurées (Images, Textes bruts).
*   **Flexibilité** : On stocke d'abord, on analyse plus tard.
*   **Couches** : Bronze (Brut), Silver (Nettoyé), Gold (Enrichi par IA).
*   **Usage** : Idéal pour l'IA (NLP sur les avis, Vision sur les photos).

## 2. Le Data Warehouse (Notre dossier )
Le Data Warehouse est optimisé pour les **données structurées** et le reporting décisionnel.
*   **Rigidité** : Les données doivent suivre un schéma précis (tables SQL).
*   **Performance** : Conçu pour des requêtes SQL rapides.
*   **Usage** : Tableaux de bord pour le décideur urbain (moyennes de prix, statistiques par quartier).

## 3. Pourquoi les deux ?
Dans ce projet, le Data Lake sert de "laboratoire" pour extraire des connaissances (Sentiments, Qualité photo) à partir de données brutes. Ces connaissances sont ensuite envoyées vers le Data Warehouse pour être présentées au décideur sous forme de chiffres clairs.

## Conclusion
Vous avez construit un écosystème hybride performant, respectant les standards de l'industrie Data actuelle.
