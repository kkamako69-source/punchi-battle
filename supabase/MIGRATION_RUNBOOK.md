# Procédure sûre des migrations — Punchi Battle

## État vérifié le 8 décembre 2026

Le projet hébergé `ppuhpuuuxohokuzfctpq` contient 12 migrations. Les préfixes des 12 fichiers de `supabase/migrations/` correspondent maintenant exactement aux versions listées par `supabase_migrations.schema_migrations`.

Cette correction a renommé les fichiers locaux pour rétablir la traçabilité. Elle n'a exécuté aucun SQL et n'a modifié aucune table, policy, donnée, clé ni configuration Auth.

## Règles obligatoires

1. Une migration déjà appliquée est immuable : ne pas réécrire son SQL pour corriger le schéma.
2. Pour tout changement futur, créer un nouveau fichier avec `supabase migration new nom-descriptif`.
3. Vérifier les versions locales et distantes avec `supabase migration list` avant un push.
4. Toute différence inattendue doit être comprise avant d'utiliser `migration repair`. Ne pas réparer l'historique pour masquer un écart.
5. Tester sur un projet Supabase de développement isolé, puis exécuter les advisors et vérifier les policies/RLS.
6. Réexaminer les privilèges de table, de colonne et les vues après chaque changement. Toute nouvelle table dans un schéma exposé doit avoir RLS activé et des GRANT explicites.
7. Ne jamais copier de données Auth ou de données personnelles de production dans `seed.sql`.

## Commandes de vérification

Après installation du Supabase CLI et authentification :

```bash
supabase link --project-ref ppuhpuuuxohokuzfctpq
supabase migration list
supabase db advisors
```

Avant tout déploiement d'une nouvelle migration, faire une sauvegarde vérifiable et utiliser un environnement de développement pour valider la migration. La base locale doit être réinitialisée uniquement localement ; ne jamais utiliser `db reset --linked` sur le projet de production.

## Contrôles automatiques du dépôt

`python tools/check_supabase_schema.py` vérifie les contrats de sécurité SQL et la liste exacte des 12 versions suivies par Git. Le test est statique : il ne remplace pas un test pgTAP ni une comparaison réelle avec la base distante.
