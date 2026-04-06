# Guide 05 : Cacher ses Secrets (Clés API)

Quand vous utilisez des services comme OpenAI, on vous donne une "clé" (un long code secret). C'est comme votre mot de passe de carte bleue. Si quelqu'un le vole, il peut dépenser votre argent.

## 1. Ne jamais écrire une clé dans le code
Si vous écrivez `cle = "sk-12345"` dans votre script et que vous envoyez ce script à un ami, il a votre clé. C'est dangereux.

## 2. La solution : Le fichier .env
On crée un fichier texte caché appelé `.env` (point env). 
On y écrit nos secrets comme ça :
```text
OPENAI_API_KEY=ma_cle_super_secrete
```

## 3. Comment Python lit le secret ?
On utilise une petite bibliothèque appelée `python-dotenv`. Elle va lire le fichier caché et donner la clé à Python de manière sécurisée.

## Ce qu'il faut retenir
Un bon Data Scientist ne laisse jamais ses clés traîner. Utiliser un fichier `.env` est le premier réflexe de sécurité à avoir.
