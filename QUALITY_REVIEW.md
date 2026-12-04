# Programme de revue qualité

Ce dépôt utilise le même contrôle qualité que les autres projets de l’écosystème.

## Lancer la revue localement

Avec Python 3.12 ou ultérieur, sans bibliothèque à installer :

```sh
python tools/review_errors.py --json quality-report.json
```

Le programme vérifie les fichiers attendus, les pages HTML complètes, les identifiants dupliqués, les liens et ressources locales, les ouvertures d’onglets externes, les URL de développement oubliées et certains motifs de secrets ou d’authentification dangereux. Le profil du dépôt est défini dans `quality-config.json`.

## Contrôle automatique

GitHub Actions exécute la revue sur chaque push vers `main`, chaque pull request et chaque semaine. Les erreurs bloquent le contrôle ; les avertissements et réglages externes sont conservés dans le rapport JSON. Le rapport est téléchargeable depuis l’onglet Actions pendant 14 jours.

## Ce que ce contrôle ne remplace pas

Une analyse statique ne prouve pas qu’un parcours fonctionne dans un vrai navigateur. Avant une mise en production, il faut aussi tester les pages sur mobile et ordinateur, les formulaires, les comptes de test, les permissions, les services externes, les courriels/SMS et la restauration des sauvegardes. Aucun secret ni mot de passe réel ne doit être ajouté au dépôt.
