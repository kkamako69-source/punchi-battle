# Punchi Battle — L’Arène des Mots

Punchi Battle est une plateforme de battles de punchlines : un thème est ouvert, les MC proposent leurs textes, une modération valide les participations, puis les membres votent.

## État vérifié au 8 décembre 2026

- Le portail propose l’inscription/connexion par e-mail et un parcours téléphone préparé ; le SMS reste indisponible tant qu’un fournisseur et ses protections ne sont pas configurés.
- Les menus **Arène**, **Classement** et **Mon profil** sont trois écrans distincts ; ils restent verrouillés tant que le compte n’est pas authentifié et que la version courante de la politique n’a pas été acceptée.
- La base PostgreSQL utilise huit tables avec RLS ; l’audit du 8 décembre confirme l’absence de privilèges de table anonymes et une seule vue de classement `security_invoker`.
- Les coordonnées principales restent dans Supabase Auth. Les coordonnées secondaires sont dans une table privée distincte.
- Les visiteurs anonymes n’ont aucun privilège SQL de lecture ou d’écriture sur les huit tables.
- Les six thèmes de départ restent inactifs jusqu’à ce qu’un administrateur vérifié ouvre le premier cycle.
- L’ancienne maquette locale est conservée dans le code historique, mais elle est masquée dans le parcours membre : aucun faux score n’est présenté comme un résultat réel.

## Parcours de compte

**E-mail :** adresse + mot de passe (12 caractères minimum) + confirmation de l’adresse par e-mail.

**Téléphone :** OTP SMS à six chiffres au format international E.164. Le Congo (+242) est prérempli, les indicatifs internationaux sont acceptés. Le pseudo est facultatif lors d’une connexion par téléphone à un compte existant.

**Gestion du compte :** modification du pseudo/nom/biographie, récupération du mot de passe e-mail et renouvellement du consentement.

**Coordonnées secondaires :** e-mail et/ou téléphone facultatifs, conservés dans `profile_contacts`, visibles uniquement par le membre propriétaire. Ces coordonnées secondaires ne sont pas vérifiées par le formulaire et ne constituent pas un moyen de récupération du compte.

**Consentement :** chaque compte doit accepter la version courante de la politique ; l’acceptation est enregistrée dans `account_consents` et les policies RLS la vérifient. Les coordonnées ne sont jamais rendues publiques.

## Croissance communautaire

Voir [PUNCHI_GROWTH_ENGINE.md](PUNCHI_GROWTH_ENGINE.md) pour le Season Passport, les Share Cards, les défis communautaires, les règles de vote et la boucle de découverte. Ces fonctions sont des spécifications, pas encore des fonctionnalités déployées.

## À terminer avant l’ouverture publique

1. Configurer l’URL de redirection et un SMTP personnalisé pour les e-mails.
2. Activer l’authentification téléphonique et choisir un fournisseur SMS (Twilio, Vonage, MessageBird ou autre pris en charge). Aucun fournisseur ni abonnement SMS payant n’a été activé.
3. Configurer CAPTCHA et les limites de l’OTP pour éviter les abus et les frais SMS.
4. Compléter l’identité légale et les coordonnées du responsable dans la notice, puis faire vérifier les obligations de traitement et de transfert international applicables en République du Congo.
5. Faire vérifier l’identifiant Auth de l’administrateur et lui attribuer explicitement le rôle `admin` selon [la procédure de modération](supabase/MODERATION.md), puis valider les parcours avec deux comptes.

Voir [Configuration Supabase](supabase/CONFIGURATION.md) et [Politique de confidentialité](politique-confidentialite.html).

## Architecture

Le démarrage, les parcours d’accès et le refus d’accès anonyme à la console de modération sont couverts par un test Playwright mobile. Les dix-sept migrations locales correspondent à l’historique Supabase du 8 décembre. Les contrôles navigateur ne remplacent pas les tests de bout en bout avec deux comptes réels.


- `index.html` : entrée publique éditoriale, portail d’accès et espace membre Arène/Participer/Classement/Profil/Paramètres.
- L’ancien prototype local intégré au fichier est conservé comme référence historique, masqué de l’interface publique ; ses faux scores et anciens écrans ne sont pas présentés comme des données réelles.
- `supabase.js` : client navigateur épinglé à `@supabase/supabase-js@2.119.2`, avec clé publishable uniquement.
- `supabase/migrations/` : dix-sept migrations SQL versionnées et appliquées au projet Supabase.
- `supabase/seed.sql` : six thèmes de départ désactivés.
- `supabase/database.types.ts` : types TypeScript générés à partir du schéma live.
- `moderation/` : console de modération distincte, fermée par rôle côté base.
- `supabase/MODERATION.md` : procédure d’attribution du premier rôle administrateur et règles de contrôle.
- `supabase/README.md` : architecture réelle, sécurité, privilèges et état.
- `supabase/CONFIGURATION.md` : URL Auth, e-mail, SMS, CAPTCHA, modération et lancement.
- `politique-confidentialite.html` : notice provisoire à compléter et valider.
- `RESEARCH_AND_ROADMAP.md` : recherches, licences et étapes suivantes.

## Sécurité

Les huit tables sont protégées par RLS. Le consentement versionné est vérifié au niveau PostgreSQL : masquer les menus dans le navigateur n’est pas la seule barrière. Les rôles `PUBLIC` et `anon` n’ont aucun droit de table sur les données membres. Les coordonnées privées utilisent des droits limités et des policies propriétaire-seul.

Les votes sont uniques par compte et par participation. Un compteur agrégé est maintenu par une fonction privée. Les statuts de modération et les horodatages ne peuvent pas être choisis librement depuis le navigateur. Des limites anti-spam transactionnelles s’appliquent aux punchlines et aux commentaires.

Ne place jamais une clé `sb_secret_...`, `service_role`, un mot de passe PostgreSQL ou un secret SMTP/SMS dans GitHub ou dans le navigateur.

## Contrôles locaux

```sh
python tools/check_site.py
node tools/check_inline_js.cjs
node --input-type=module --check < supabase.js
python tools/check_supabase_schema.py
python tools/check_punchi_frontend.py
```

GitHub Actions lance les contrôles HTML, JavaScript, module Supabase, schéma et contrat front-end. CodeQL analyse le JavaScript et Dependabot suit les actions GitHub.

## Liens

- [Dépôt GitHub](https://github.com/kkamako69-source/punchi-battle)
- [Site](https://kkamako69-source.github.io/punchi-battle/)
- [Supabase](https://supabase.com/dashboard/project/ppuhpuuuxohokuzfctpq)
- [Audit continu Supabase](https://supabase.com/dashboard/project/ppuhpuuuxohokuzfctpq/explorer/notebook/409399d0-c7c0-4b40-a58c-7fa04c74025d)
- [Audit Membres & confidentialité](https://supabase.com/dashboard/project/ppuhpuuuxohokuzfctpq/explorer/notebook/a142201c-92b8-4405-b69a-d71c9e15ddd0)
- [Politique de confidentialité](politique-confidentialite.html)

## Programme de revue qualité

Le dépôt possède maintenant un contrôle statique commun, exécuté à chaque pull request, sur les commits de `main` et chaque semaine. Lance `python tools/review_errors.py --json quality-report.json` pour produire un rapport. Voir [QUALITY_REVIEW.md](QUALITY_REVIEW.md) pour les contrôles et leurs limites.


## Surveillance automatisée

Le workflow vérifie le site public et la santé de Supabase Auth. Son contrôle Data API envoie uniquement la clé publishable dans l'en-tête `apikey`, puis vérifie qu'une requête anonyme sur les thèmes est rejetée par une erreur de privilège PostgreSQL (`42501` / `permission denied`). Ce contrôle confirme le refus d'accès anonyme ; il ne prétend pas valider la lecture d'un membre connecté ni mesurer la latence des requêtes authentifiées. La santé réelle du projet et les parcours des membres restent à vérifier dans Supabase et avec des comptes de test.


## Console de modération

La console privée est disponible à l'adresse [Espace de modération](https://kkamako69-source.github.io/punchi-battle/moderation/). Elle permet de créer et d'ouvrir les thèmes, de publier/masquer les punchlines et commentaires, et de traiter les signalements. Le lien dans l'espace membre n'apparaît qu'après vérification de `public.is_moderator()`; PostgreSQL applique les mêmes contrôles de son côté.

**Aucun administrateur n'a été ajouté automatiquement.** La table privée des modérateurs est vide au dernier contrôle. Le propriétaire doit copier l'UUID exact de son compte dans Supabase Auth puis effectuer l'insertion documentée dans [MODERATION.md](supabase/MODERATION.md). Les six thèmes restent donc fermés jusqu'à cette activation explicite.
