# VeillePerso

Veille tech automatisée qui tourne sur mon Mac Mini M4.

Chaque matin le script récupère des articles depuis plusieurs flux RSS (Hacker News, Ars Technica, TechCrunch, dev.to, etc.), les note avec un LLM local via Ollama, et m'envoie les 5 meilleurs sur Discord.

## Pourquoi

J'en avais marre de passer 30 min chaque matin à scroller Hacker News, Reddit, Twitter... La plupart des plateformes sont devenues inutilisables, remplies de posts clickbait et de gens qui font de la promo. Maintenant j'ouvre juste Discord le matin et c'est réglé.

## Fonctionnement

1. Récupère les articles de 7 flux RSS
2. Déduplique (URL + similarité de titre)
3. Le LLM local (`qwen3:4b`) note chaque article de 1 à 10
4. Envoie les 5 meilleurs sur Discord via webhook

Ollama tourne en natif sur le Mac (pas dans Docker, sinon il peut pas utiliser Metal).

## Installation

Il faut Ollama installé sur la machine + Docker.

```bash
ollama pull qwen3:4b
git clone https://github.com/bdias51/veille_perso.git
cd veille_perso
cp .env.example .env
# remplir DISCORD_WEBHOOK_URL dans .env
docker build -t veille_perso .
docker run -d --name veille_perso --restart unless-stopped --env-file .env -v veille_data:/app/data veille_perso
```

Le scheduler lance le pipeline tous les jours à 4h (Europe/Paris).

Pour tester sans attendre :
```bash
docker run --rm --env-file .env -v veille_data:/app/data veille_perso python -m src.main --now
```

Le reste de la config est dans `.env.example`.
