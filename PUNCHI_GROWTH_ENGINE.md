# Punchi Battle — Growth Loop & Season Passport

Mise à jour : 4 décembre 2026

## Vision

Transformer Punchi Battle d'un simple formulaire de punchline en une arène communautaire où les créateurs reviennent pour participer, progresser et partager leurs créations. Le lancement doit rester progressif : aucune mécanique de compétition ne doit être annoncée comme active tant que le parcours de compte, la modération et les votes n'ont pas passé les tests.

## 1. Boucle virale saine

1. Un thème est présenté sur TikTok, YouTube Shorts ou Facebook.
2. Le créateur arrive sur Punchi Battle depuis un lien direct vers le thème.
3. Il s'inscrit ou se connecte, accepte la politique courante et publie sa création.
4. La modération approuve ou refuse avec un motif clair.
5. Une participation publiée peut générer une carte de partage avec son lien.
6. Les amis découvrent la participation, puis rejoignent l'arène s'ils veulent créer à leur tour.

Ne pas récompenser les invitations seules. Une recommandation ne compte que lorsque la nouvelle personne confirme son compte et réalise une action créative réelle, après contrôles anti-abus.

## 2. Season Passport

Une saison dure quatre semaines et comporte :
- un thème principal ;
- un calendrier de défis hebdomadaires ;
- des participations publiées et modérées ;
- un historique individuel des créations ;
- un classement de saison, distinct du classement général ;
- une carte récapitulative exportable.

Les badges doivent récompenser des actions réelles : première participation approuvée, trois thèmes complétés, collaboration, ou régularité. Éviter les badges achetables ou la progression par likes automatisés.

## 3. Votes crédibles

- Un compte membre peut voter une seule fois par participation, conformément à la contrainte unique déjà prévue.
- Afficher les règles et la période de vote avant l'ouverture.
- Mélanger l'ordre des participations pour limiter le biais de position.
- Ne pas afficher de compteur de vote trompeur ; préciser quand un résultat est provisoire.
- Geler les résultats à la clôture et conserver un journal d'événements de modération.
- Prévoir un recours pour les participations signalées ou les résultats contestés.
- Détecter les volumes anormaux sans sanction automatique irréversible : revue humaine avant action.

## 4. Share Cards

Une carte de partage peut contenir :
- pseudo public et avatar seulement si le membre en a choisi un ;
- extrait de la punchline déjà publiée ;
- nom du thème, numéro de saison et statut officiel ;
- lien direct vers la participation.

Sécurité :
- jamais générer une carte pour un brouillon, une participation cachée ou un compte supprimé ;
- échapper le texte pour prévenir l'injection HTML ;
- limiter la longueur et protéger le design contre les textes très longs ;
- proposer un aperçu avant téléchargement ;
- ne pas afficher l'e-mail ou le téléphone du membre ;
- permettre de signaler une carte et de retirer son partage si la participation devient masquée.

## 5. Découverte et langues

- D'abord français et Lingala pour le MVP, avec une interface stable sur mobile.
- Ajouter les langues supplémentaires par traduction relue par un humain.
- Filtrer les thèmes par langue et permettre au membre de choisir la langue de son texte.
- Les lieux et villes peuvent rester facultatifs ; ne pas collecter la géolocalisation précise.
- Prévoir de petites pages publiques partageables pour les battles et thèmes actifs, sans exposer les coordonnées des membres.

## 6. Sécurité et équité

- Conserver la séparation des profils publics et contacts privés.
- Vérifier RLS avec plusieurs comptes de test avant ouverture.
- Ajouter CAPTCHA et limitation de débit avant les opérations publiques.
- Protéger les endpoints d'inscription, commentaire, vote et création de participation.
- Une personne bloquée ou sanctionnée doit avoir une voie de contestation adaptée.
- Les mineurs et les contenus sensibles nécessitent des règles et contrôles spécifiques avant publication.
- Les classements doivent respecter les règles publiées et ne jamais présenter un score artificiel comme un résultat organique.

## 7. Priorités de réalisation

### P0 — avant bêta publique
- Parcours de compte validé de bout en bout.
- Modération protégée pour participations et commentaires.
- CAPTCHA / rate limit et signalement.
- Vérification du vote unique, des autorisations et de la séparation des comptes.
- Sauvegarde, récupération et journal d'audit.

### P1 — première saison
- Pages de thèmes partageables.
- Season Passport et historique des créations.
- Share Cards pour créations approuvées.
- Classement saisonnier avec règles explicites.
- Page de résultats archivés.

### P2 — croissance contrôlée
- Programme de créateurs ambassadeurs sur invitation, sans récompense à l'inscription seule.
- Défis partenaires et duels de villes/langues.
- Statistiques publiques agrégées de saison.
- Notifications e-mail optionnelles pour les thèmes et résultats, avec consentement révocable.

## 8. Mesures

- Visiteurs vers inscriptions confirmées.
- Comptes qui publient une première participation approuvée.
- Membres qui reviennent dans les 7 et 28 jours.
- Participations uniques par saison.
- Partages de cartes et arrivées depuis les liens de partage.
- Taux de signalement et temps de modération.
- Incidents anti-abus et faux votes confirmés.
- Résultats de vote contestés et résolus.

La croissance est réussie quand les créateurs reviennent pour produire, pas quand ils s'inscrivent puis disparaissent.
