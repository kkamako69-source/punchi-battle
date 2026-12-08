# Attribution du premier administrateur — Punchi Battle

## État actuel

Le backend de modération et la console `/moderation/` sont prêts, mais **aucun rôle n'a été attribué**. La table privée `private.moderators` est volontairement vide. En conséquence, le panneau doit refuser tout compte ordinaire.

L'accès repose sur l'UUID du compte Supabase Auth, pas sur le pseudo, l'adresse e-mail, le numéro de téléphone, `user_metadata` ou le fait d'être le premier compte créé.

## Procédure du propriétaire

1. Ouvre le projet Supabase : https://supabase.com/dashboard/project/ppuhpuuuxohokuzfctpq
2. Va dans **Authentication → Users**.
3. Connecte-toi au compte qui doit être propriétaire de Punchi Battle. Vérifie l'adresse ou le numéro affiché dans le tableau de bord, puis copie l'UUID de cette ligne. Ne partage pas le mot de passe ou un jeton d'accès.
4. Ouvre **SQL Editor** avec un compte ayant les droits d'administration de la base.
5. Remplace les deux chaînes `REMPLACER_PAR_UUID_AUTH_VERIFIE` dans le SQL suivant par ce même UUID, puis exécute le SQL.

```sql
insert into private.moderators (user_id, role, created_by)
values (
  'REMPLACER_PAR_UUID_AUTH_VERIFIE'::uuid,
  'admin',
  'REMPLACER_PAR_UUID_AUTH_VERIFIE'::uuid
)
on conflict (user_id)
do update set role = 'admin';
```

6. Vérifie que la ligne correspond au bon UUID :

```sql
select user_id, role, created_at
from private.moderators
where user_id = 'REMPLACER_PAR_UUID_AUTH_VERIFIE'::uuid;
```

7. Déconnecte-toi de Punchi Battle, reconnecte-toi avec ce même compte, puis ouvre [la console de modération](https://kkamako69-source.github.io/punchi-battle/moderation/).

## Ajouter un modérateur plus tard

L'administrateur peut demander l'UUID Auth exact de la personne, vérifier son identité hors application, puis exécuter depuis SQL Editor :

```sql
insert into private.moderators (user_id, role, created_by)
values (
  'UUID_AUTH_DU_MODERATEUR_VERIFIE'::uuid,
  'moderator',
  'UUID_AUTH_DE_L_ADMIN'::uuid
)
on conflict (user_id)
do update set role = 'moderator';
```

Pour révoquer un rôle, confirmer l'UUID puis supprimer uniquement cette ligne :

```sql
delete from private.moderators
where user_id = 'UUID_AUTH_A_REVOQUER'::uuid;
```

## Garanties de sécurité

- Ne jamais attribuer automatiquement le rôle au premier compte, au premier inscrit ou à un compte dont le pseudo ressemble à celui du propriétaire.
- Ne jamais mettre un UUID administrateur dans le JavaScript public, dans une variable HTML ou dans `user_metadata`.
- Le navigateur ne possède aucune permission INSERT, UPDATE ou DELETE sur `private.moderators`.
- `public.is_moderator()` vérifie le rôle depuis PostgreSQL et exige le consentement de confidentialité courant.
- Les tables de thèmes, participations, commentaires et signalements ont leurs propres policies RLS et droits de colonne. Cacher le bouton ne suffit pas et n'est pas considéré comme une protection.
- `private.moderation_audit` est volontairement inaccessible en lecture aux rôles clients. Les changements de thèmes et de statut sont journalisés par un trigger privé.
- Prévoir au moins un deuxième administrateur de confiance après vérification d'identité, afin d'éviter de perdre l'accès si le compte propriétaire devient indisponible.

## Limites actuelles

La console gère les thèmes, la validation/masquage des participations et commentaires, ainsi que le traitement des signalements. Elle ne gère pas encore l'attribution des rôles, les bannissements de comptes ni l'export du journal d'audit. Ces fonctions ne doivent pas être simulées par une simple logique front-end.
