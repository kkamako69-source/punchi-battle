# Procédure sûre des migrations — Punchi Battle

## État vérifié le 8 décembre 2026

Le projet hébergé `ppuhpuuuxohokuzfctpq` contient 17 migrations. Les préfixes des 16 fichiers de `supabase/migrations/` correspondent maintenant exactement aux versions listées par `supabase_migrations.schema_migrations`.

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

`python tools/check_supabase_schema.py` vérifie les contrats de sécurité SQL et la liste exacte des 17 versions suivies par Git. Le test est statique : il ne remplace pas un test pgTAP ni une comparaison réelle avec la base distante.


## Durcissement des privilèges membres — 8 décembre 2026

Deux migrations supplémentaires appliquées au projet distant limitent désormais les droits :
- `20261208130018_restrict_authenticated_table_privileges` retire les privilèges administratifs au niveau table, tout en gardant SELECT et les suppressions métier autorisées par RLS.
- `20261208130050_restore_member_column_write_privileges` accorde INSERT/UPDATE uniquement aux colonnes nécessaires au parcours membre.

Contrôle après déploiement :
- toutes les permissions de table `TRUNCATE`, `TRIGGER`, `REFERENCES` et `MAINTAIN` sont false pour `authenticated` ;
- les seules suppressions de table sont entries, votes, comments et profile_contacts, sous RLS ;
- les champs d'écriture attendus sont testés avec `has_column_privilege` ;
- aucun droit de lecture/écriture anonyme n'a été ajouté.

Le second contrôle a été exécuté immédiatement après le premier déploiement afin de vérifier que les droits métier par colonne fonctionnaient encore ; l'état final a été confirmé par des requêtes SQL sur la base hébergée.


## Rôles de modération et console

Les migrations `20261208130942_secure_moderation_roles_and_workflows` et `20261208131040_optimize_moderator_policy_checks` ajoutent le contrôle des rôles, les files de validation et les traces d'audit. Le tableau des modérateurs est privé et ne peut pas être modifié par un membre depuis l'API.

Le panneau public `/moderation/` n'affiche ses fonctions qu'après un appel à `public.is_moderator()`. Cette vérification d'interface n'est pas l'unique barrière : les mêmes restrictions sont appliquées par les policies RLS et les GRANT SQL. Le journal privé `private.moderation_audit` ne reçoit volontairement aucun droit ni policy de lecture pour les rôles client ; le conseil Supabase « RLS enabled no policy » sur cette table est attendu.

**Premier administrateur :** aucun compte n'a été promu automatiquement. Le propriétaire doit relever l'UUID Auth depuis Authentication → Users et appliquer l'instruction contrôlée de `MODERATION.md`. Ne pas sélectionner arbitrairement le premier compte ou un utilisateur à partir de son adresse e-mail.


## Protection du texte des participations

La migration `20261208131518_protect_moderated_entry_content` ajoute un trigger SECURITY INVOKER avec `search_path` vide. Un auteur ne peut modifier son texte et son thème que tant que sa participation lui appartient et reste pending. Un modérateur peut changer le statut, mais ne peut pas réécrire le contenu d'un autre membre. Le contrôle statique exige la présence de ce trigger.
