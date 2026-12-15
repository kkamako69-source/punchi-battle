# Recherche technique et données — Punchi Battle

Dernière vérification documentaire : 24 novembre 2026.

## Choix recommandé pour le premier backend

**Supabase (PostgreSQL + Auth + Row Level Security)** est le meilleur point de départ pour le prototype Punchi Battle :
- les liens entre profils, thèmes, participations, votes et commentaires sont relationnels ;
- Auth gère l'identité et les sessions ;
- PostgreSQL impose des contraintes d'unicité (un vote par personne et par participation) ;
- RLS applique les autorisations directement au niveau des lignes.

Références officielles :
- Supabase Database : https://supabase.com/docs/guides/database/overview
- Supabase Auth : https://supabase.com/docs/guides/auth
- RLS : https://supabase.com/docs/guides/database/postgres/row-level-security
- Clés API et sécurité : https://supabase.com/docs/guides/api/api-keys

**Budget :** le tarif Free affiché lors de la recherche comprend une base Postgres de 500 MB et peut mettre en pause les projets inactifs après une semaine. Cela convient à une maquette ou un lancement très limité, à condition de prévoir des exports de sauvegarde et de contrôler les quotas. Voir https://supabase.com/pricing.

## Sécurité des comptes

Ne conserve jamais les mots de passe dans `localStorage` ni dans une table publique. Pour une authentification maison côté serveur, OWASP recommande des fonctions lentes et salées comme Argon2id, scrypt ou bcrypt ; jamais un simple hachage rapide. Pour Punchi Battle, le choix prioritaire est de déléguer l'identité à Supabase Auth plutôt que de recréer ce mécanisme.

Références :
- OWASP Password Storage : https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- OWASP Authentication : https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html

## Jeu de données linguistique candidat — Lingala

Deux corpus de Bantu Languages Initiative sont disponibles sur Hugging Face et portent explicitement la licence CC-BY-4.0 :

- **LRSC — Lingala Read Speech Corpus** : https://huggingface.co/datasets/BantuLanguagesInitiative/LRSC. Environ 5,01 heures de parole lue et 2 940 énoncés avec transcription. C'est le point de départ le plus adapté pour tester une recherche vocale ou une transcription en Lingala.
- **CSRC — Congolese Speech Radio Corpus** : https://huggingface.co/datasets/BantuLanguagesInitiative/CSRC. Environ 97 779 segments et 690,35 heures de radio en Lingala, Kikongo et Tshiluba, sans transcriptions de référence. Il convient plutôt à l'apprentissage auto-supervisé et à l'adaptation acoustique ; le téléchargement est volumineux.

Ces corpus concernent la reconnaissance et la recherche vocale, pas la génération de punchlines. Ne pas les utiliser pour cloner la voix d'un locuteur. Avant toute utilisation, conserver l'attribution aux auteurs du dataset original et à Bantu Languages Initiative, vérifier la carte de chaque dataset, les conditions de consentement et les limites du corpus. Ne pas redistribuer l'audio sans vérifier les droits.

Sources : https://huggingface.co/datasets/BantuLanguagesInitiative/LRSC · https://huggingface.co/datasets/BantuLanguagesInitiative/CSRC

## Règles de données à conserver

- Ne pas aspirer des paroles protégées ni des commentaires privés pour alimenter la plateforme.
- Laisser chaque artiste publier ses propres textes et choisir la visibilité.
- Garder une piste de modération et un mécanisme de signalement.
- Ne pas stocker les mots de passe, numéros de paiement ou secrets d'API dans les tables accessibles au public.
- Séparer les données fictives de démo des données réelles.
- Ajouter des jeux de test synthétiques, clairement identifiés, plutôt que d'utiliser les données personnelles de vraies personnes.

## État du backend au 24 novembre 2026

Le projet Supabase `punchi-battle` a été créé dans `Specimens Org`, région `eu-west-3` (Paris), avec un devis initial de création à **0 USD/mois**. L’état observé est `ACTIVE_HEALTHY`. Les deux migrations sont appliquées ; six tables existent et RLS est activée sur chacune. Le seed contient six thèmes, tous inactifs. Aucun profil, vote, commentaire ou texte utilisateur n’est encore présent.

Les conseillers Supabase ne signalent pas d’alerte de sécurité ni de santé. Les alertes de performance restantes sont uniquement des index non encore utilisés dans une base vide ; deux index couvrant les clés propriétaires des votes et commentaires ont été ajoutés pour éviter des scans lors des consultations par utilisateur.

**Important :** la page GitHub Pages reste une démonstration locale. Le fait que la base existe n’active pas encore l’inscription, les votes ou les publications partagés. L’intégration front-end doit être faite et testée avec deux comptes et un visiteur anonyme avant ouverture publique.
## Prochaines étapes

1. Configurer l’URL du site, l’URL de redirection et un SMTP personnalisé pour les inscriptions du public.
2. Tester l’authentification e-mail avec deux comptes réels et la confirmation des adresses.
3. Activer un thème uniquement quand les règles et la modération sont prêtes.
4. Créer une interface de modération protégée avant l’ouverture plus large.
5. Tester la lecture anonyme, la séparation des comptes, les votes, leur retrait et les compteurs publics.
6. Préparer les sauvegardes, contrôler les quotas et vérifier les journaux après les premières connexions.

## Catalogue musical et métadonnées : limites d'utilisation

Les sources audio sous licence Creative Commons ne sont pas automatiquement utilisables dans des clips commerciaux, des publicités ou des morceaux publiés. Il faut vérifier la licence de chaque fichier et conserver sa provenance.

- **MTG-Jamendo** : environ 55 000 pistes annotées avec des tags de style/ambiance. Les métadonnées sont CC BY-NC-SA 4.0 et l'ensemble est destiné à la recherche/non-commercial ; les enregistrements ont chacun leur licence. Ne pas l'utiliser comme banque sonore pour Smoke Party ou les clips monétisés sans autorisation écrite de Jamendo et validation des droits individuels.
- **Free Music Archive (FMA)** : un pack HF annonce 106 199 morceaux/segments, 8 104 heures et environ 593 GB. Les métadonnées du dataset sont CC BY 4.0 mais les pistes ont des licences variées. Le volume est trop élevé pour le prototype ; choisir seulement des fichiers individuels dont les licences permettent explicitement l'usage souhaité.
- Ces catalogues peuvent aider la recherche, la classification et le prototypage d'outils ; ils ne sont pas des sources de paroles ou de punchlines.

Sources candidates : https://mtg.github.io/mtg-jamendo-dataset/ · https://huggingface.co/datasets/benjamin-paine/free-music-archive-full


## État actualisé au 24 novembre 2026 — parcours membre et contacts

Le backend a maintenant **10 migrations appliquées**, huit tables avec RLS et 22 policies. Les rôles `PUBLIC` et `anon` n’ont aucun privilège SQL sur les tables membres. Les opérations sont ouvertes aux membres authentifiés seulement lorsque leur consentement courant figure dans `account_consents`.

Le parcours comprend :
- inscription/connexion e-mail + mot de passe, avec confirmation e-mail ;
- inscription/connexion par OTP SMS en E.164, du Congo ou de tout autre pays ;
- verrouillage des menus Battles, Classement et Mon profil avant authentification et consentement ;
- stockage séparé des coordonnées secondaires dans `profile_contacts`, visible uniquement par leur propriétaire ;
- enregistrement append-only de la version de la politique acceptée ;
- contrôles CI du HTML, des références DOM, du module Supabase, des privilèges privés et des formulaires.

**Services à configurer avant le lancement :** SMTP personnalisé, fournisseur SMS, CAPTCHA et rate limits. Aucun fournisseur SMS payant n’est activé. Le téléphone peut être recyclé ; une adresse e-mail contrôlée est recommandée pour limiter le risque de perte d’accès. Les coordonnées secondaires restent facultatives et non vérifiées.

**Vie privée / droit :** la notice est provisoire et ne doit pas être présentée comme une preuve de conformité. Le responsable doit compléter son identité et son contact, puis vérifier les obligations de la loi congolaise 29-2019, la CNPD créée par la loi 5-2025 et les transferts transfrontaliers. Le projet Supabase est dans eu-west-3 Paris : le choix de région encadre l’emplacement principal, mais n’est pas à lui seul une garantie de conformité ni d’exclusivité du traitement dans cette région.

Sources officielles :
- Loi n° 29-2019 (Journal officiel SGG) : https://www.sgg.cg/JO/2019/congo-jo-2019-45.pdf
- Loi n° 5-2025 (CNPD) : https://www.oarh.cg/wp-content/uploads/2026/09/Loi-n%C2%B05-2025-du-29-mars-2025-portant-creation-de-la-commission-nationale-pour-la-protection-des-donnees-a-caractere-personnel.pdf
- Décret n° 2025-538 (nomination des membres CNPD) : https://www.sgg.cg/JO/2026/congo-jo-2026-5-2.pdf
- Authentification téléphone Supabase : https://supabase.com/docs/guides/auth/phone-login
- Risque de réattribution des numéros : https://supabase.com/docs/guides/auth/passwords
- Résidence et traitement des données Supabase : https://supabase.com/docs/guides/platform/regions

## Évolution et maintenance

- Préférer des métadonnées structurées sous CC0 (par exemple Wikidata) et un catalogue d'enregistrements avec licences individuelles.
- Conserver sur chaque ressource : URL source, auteur, date de récupération, langue, licence, attribution et preuve de permission.
- Dédupliquer les médias et mettre en cache les résultats côté serveur ; ne pas faire une requête API par visiteur.
- Prévoir backoff/exponential retry, limites par IP/utilisateur et une file de modération.
- Maintenir les jeux de test synthétiques distincts des créations et données personnelles des artistes.

## Audit opérationnel vérifié au 4 décembre 2026

Ce bloc remplace les instantanés historiques plus haut pour l'état courant du projet. Les sections datées du 24 novembre sont conservées comme historique.

- Statut Supabase observé : `ACTIVE_HEALTHY`.
- PostgreSQL : version `17.12.0.000`, région `eu-west-3` (Paris).
- Migrations appliquées : **12**, jusqu'à `20261124124219_add_member_leaderboard_rank`.
- Tables du schéma public : **8** — `profiles`, `themes`, `entries`, `votes`, `comments`, `reports`, `profile_contacts`, `account_consents`.
- Sécurité : RLS activé sur les huit tables ; contrôle SQL effectué le 4 décembre : **22 policies** au total.
- État des données : les huit tables sont encore vides selon l'inspection live. Aucun profil, texte, vote ou commentaire réel n'a été créé lors de cet audit.
- Audit Supabase : les contrôles security, performance et health étaient complets, sans finding au seuil warning ; l'advisor de sécurité ne renvoyait aucune alerte.
- Le frontend utilise une clé publishable `sb_publishable_`, non une clé `service_role`. Aucun secret privé n'a été ajouté au code navigateur lors de l'audit.

### Vérifications restantes avant ouverture publique

1. Configurer le domaine/URL de redirection Supabase Auth, un SMTP personnalisé et un fournisseur SMS approprié.
2. Ajouter CAPTCHA et limites de débit adaptées au modèle de menace et au budget.
3. Tester l'inscription, la confirmation e-mail et le parcours SMS avec des comptes de test dédiés.
4. Tester les droits avec deux membres différents et un visiteur anonyme : lecture publique prévue, isolement des profils/coordonnées, création de participation, vote unique, retrait de vote, signalement et modération.
5. Vérifier les sauvegardes, la restauration et les journaux pendant les premiers tests.
6. Activer un premier thème de test uniquement après validation des parcours de modération.

### Limite de cet audit

L'audit a vérifié le statut du projet, la structure, les migrations, les politiques RLS et les advisories. Il **n'a pas** exécuté de parcours d'inscription utilisateur de bout en bout et n'a créé ni modifié aucune donnée. Les 22 politiques sont recensées, mais leur couverture fonctionnelle doit être testée avec des identités de test avant l'ouverture publique.

## Audit opérationnel en direct — 11 décembre 2026

Cet instantané remplace les statuts plus anciens lorsqu'ils décrivent l'état courant. Contrôle effectué sur le projet Supabase connecté, sans création ni modification de données.

- Projet : `punchi-battle`, région `eu-west-3` (Paris), statut `ACTIVE_HEALTHY`, PostgreSQL `17.12.0.000`.
- Les 10 tables observées dans les schémas `public` et `private` ont RLS activée.
- `public.themes` contient 6 thèmes ; **0 thème actif**.
- `profiles`, `entries`, `votes`, `comments` et `private.moderators` contiennent chacun **0 ligne**.
- Aucun membre n'a donc encore participé au vote ou à la modération dans cette base.
- Le contrôle Supabase signale toujours **Leaked Password Protection Disabled** : la vérification des mots de passe compromis n'est pas activée.
- Le contrôle signale aussi RLS activée sans policy pour `private.moderation_audit`. Cette absence de policy maintient l'accès client fermé ; ne pas ajouter une policy publique pour faire disparaître l'avertissement.
- Huit index sont signalés comme non utilisés. La base étant encore vide, ne pas les supprimer sur la seule base de cette observation.

### Conditions de lancement à lever

1. Désigner le premier administrateur à partir de l'UUID Auth vérifié du propriétaire. Ne jamais utiliser un nom d'utilisateur, un e-mail non vérifié ou une valeur supposée pour attribuer ce rôle.
2. Activer Leaked Password Protection dans les paramètres Auth Supabase et vérifier les réglages de confirmation e-mail.
3. Configurer SMTP, CAPTCHA et limites de débit avant une ouverture publique. Le fournisseur SMS n'est pas activé ; ne pas promettre une connexion téléphonique fonctionnelle avant sa configuration et son coût réel.
4. Garder les six thèmes inactifs jusqu'à ce qu'un modérateur soit opérationnel et que la procédure de signalement soit testée.
5. Exécuter les parcours de bout en bout avec deux comptes de test et un visiteur anonyme : inscription, confirmation, consentement, séparation des profils, soumission, vote unique, retrait, commentaire, signalement et décision de modération.
6. Tester la suppression/export des données personnelles, les sauvegardes et la restauration avant d'accueillir des données réelles.

### Pistes d'innovation produit — prochaine phase

- **Saisons de battles** : thèmes organisés en saisons avec dates d'ouverture/fermeture, statut visible et historique des gagnants.
- **Carte de punchline partageable** : visuel généré côté client à partir du texte public, du pseudo et du thème, sans exposer e-mail, téléphone ou identifiants internes.
- **Profil créateur à visibilité choisie** : pseudo et biographie publics ; coordonnées privées séparées, facultatives et accessibles uniquement à leur propriétaire.
- **Vote transparent et anti-abus** : règle de vote unique appliquée en base, fermeture horodatée et journalisation des actions de modération. Ne pas afficher un classement présenté comme définitif tant que les votes ne sont pas validés.
- **Défis bilingues** : thèmes français/lingala avec traductions relues par des locuteurs ; conserver le texte original de l'artiste et ne pas générer de fausses traductions.
- **Accessibilité légère** : navigation clavier, libellés explicites, contrastes contrôlés, réduction des animations et affichage correct sur téléphone à faible débit.

Ces pistes sont un backlog, pas des fonctions déjà disponibles. Leur réalisation doit passer par des migrations testées, les politiques RLS correspondantes, des tests multi-comptes et une revue de sécurité avant activation.

### Références de contrôle

- Tableau des advisories live : Leaked Password Protection désactivée ; politique absente sur le journal privé de modération ; index non utilisés.
- Schéma live : 10 tables observées, toutes avec RLS activée.
- Données live : six thèmes inactifs et aucune donnée utilisateur dans les tables vérifiées.

Aucun réglage Auth, rôle administrateur, thème, vote ou donnée de production n'a été modifié lors de cet audit.
