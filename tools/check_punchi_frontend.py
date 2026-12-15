#!/usr/bin/env python3
"""Contract checks for the Punchi Battle Supabase browser integration."""
from __future__ import annotations

from pathlib import Path
import re
import sys
from collections import Counter
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"
CLIENT = ROOT / "supabase.js"
MODERATION_HTML = ROOT / "moderation" / "index.html"
MODERATION_CLIENT = ROOT / "moderation" / "moderation.js"


def fail(message: str) -> None:
    print("ERREUR:", message, file=sys.stderr)


class FormNestingChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.form_depth = 0
        self.div_depth = 0
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        normalized = tag.lower()
        if normalized == "form":
            self.form_depth += 1
            if self.form_depth > 1:
                self.errors.append("formulaire HTML imbriqué détecté")
        elif normalized == "div":
            self.div_depth += 1

    def handle_endtag(self, tag: str) -> None:
        normalized = tag.lower()
        if normalized == "form":
            if self.form_depth <= 0:
                self.errors.append("balise de fermeture de formulaire inattendue")
            else:
                self.form_depth -= 1
        elif normalized == "div":
            if self.div_depth <= 0:
                self.errors.append("balise de fermeture div inattendue")
            else:
                self.div_depth -= 1

    def finish(self) -> None:
        if self.form_depth:
            self.errors.append("formulaire HTML non fermé")
        if self.div_depth:
            self.errors.append("balise div non fermée")


def read_moderation_file(path: Path, label: str, errors: list[str]) -> str:
    if not path.is_file():
        errors.append(f"{label} manquant")
        return ""
    return path.read_text(encoding="utf-8")


def main() -> int:
    errors: list[str] = []
    if not HTML.is_file() or not CLIENT.is_file():
        fail("index.html ou supabase.js manquant")
        return 1

    html = HTML.read_text(encoding="utf-8")
    client = CLIENT.read_text(encoding="utf-8")
    moderation_html = read_moderation_file(MODERATION_HTML, "page de modération", errors)
    moderation_client = read_moderation_file(MODERATION_CLIENT, "client de modération", errors)
    all_html_ids = re.findall(r'\bid=["\']([^"\']+)["\']', html)
    html_ids = set(all_html_ids)
    duplicate_ids = sorted(key for key, count in Counter(all_html_ids).items() if count > 1)
    if duplicate_ids:
        errors.append("identifiants HTML en double : " + ", ".join(duplicate_ids))
    referenced_ids = set(re.findall(r'\$\(["\']([^"\']+)["\']\)', client))
    referenced_ids.update(re.findall(r'getElementById\(["\']([^"\']+)["\']\)', client))

    missing = sorted(referenced_ids - html_ids)
    if missing:
        errors.append("identifiants DOM utilisés par supabase.js absents de index.html : " + ", ".join(missing))

    if '<script type="module" src="supabase.js"></script>' not in html:
        errors.append("module Supabase absent de index.html")
    if "@supabase/supabase-js@2.119.2" not in client:
        errors.append("version du client Supabase non épinglée à 2.119.2")
    if "sb_publishable_" not in client:
        errors.append("clé publishable Supabase manquante")
    if re.search(r"sb_secret_|service_role|service-role", client, re.IGNORECASE):
        errors.append("une clé privilégiée ou référence service-role apparaît dans le client public")
    if "emailRedirectTo" not in client:
        errors.append("redirection de confirmation e-mail absente")
    if "password.length < 12" not in client:
        errors.append("contrôle minimal de longueur du mot de passe absent")
    for required in ("resetPasswordForEmail", "PASSWORD_RECOVERY", 'updateUser({ password })'):
        if required not in client:
            errors.append(f"récupération du compte e-mail manquante : {required}")
    if "pb-cloud-forgot-password" not in html or "pb-cloud-recovery-request" not in html:
        errors.append("formulaire de demande de récupération absent")
    if "pb-cloud-password-update" not in html or "pb-cloud-new-password" not in html:
        errors.append("formulaire de définition du nouveau mot de passe absent")
    if "pb-cloud-recovery-exit" not in html or "supabase.auth.resetPasswordForEmail" not in client:
        errors.append("sortie sûre et demande de récupération du mot de passe incomplètes")
    if "supabase.auth.signOut()" not in client or "passwordRecoveryPending = false" not in client:
        errors.append("fermeture de la session de récupération incomplète")
    if 'id="pb-cloud-login-password" type="password" autocomplete="current-password" required>' not in html:
        errors.append("connexion des anciens comptes limitée à la politique de nouveau mot de passe")
    if "pb-cloud-profile-form" not in html or "profiles" not in client or "profileForm.addEventListener" not in client:
        errors.append("édition du profil membre manquante")
    if "passwordRecoveryPending" not in client or "|| passwordRecoveryPending" not in client:
        errors.append("verrouillage des menus pendant la récupération du compte manquant")
    if not re.search(r"(?m)^let\s+passwordRecoveryPending\s*=\s*false\s*;", client):
        errors.append("variable passwordRecoveryPending non déclarée à l’initialisation")

    auth_listener = re.search(
        r"supabase\.auth\.onAuthStateChange\(\(event, session\) => \{([\s\S]*?)\n\s*\}\);",
        client,
    )
    if not auth_listener:
        errors.append("écouteur Supabase Auth synchrone introuvable")
    else:
        auth_handler = auth_listener.group(1)
        if re.search(r"onAuthStateChange\(\s*async", client):
            errors.append("le callback onAuthStateChange ne doit pas être async")
        if "Promise.resolve().then" in auth_handler:
            errors.append("la synchronisation Auth ne doit pas être lancée dans une microtâche")
        if "window.setTimeout(" not in auth_handler or "syncSession(session)" not in auth_handler:
            errors.append("les requêtes de session doivent être reportées après le callback Auth avec setTimeout")
        if 'event === "PASSWORD_RECOVERY"' not in auth_handler:
            errors.append("l’événement PASSWORD_RECOVERY n’est pas traité")
        if 'event === "TOKEN_REFRESHED"' not in auth_handler:
            errors.append("les renouvellements de jeton ne sont pas filtrés de la synchronisation du profil")
    if "INITIAL_SESSION is the single source of truth" not in client:
        errors.append("l’initialisation de session ne repose pas sur INITIAL_SESSION")
    for required in (
        "resetPasswordForEmail",
        "PASSWORD_RECOVERY",
        'updateUser({ password })',
        "pb-cloud-recovery-exit",
        "profileForm.addEventListener",
        '.from("profiles")',
        "display_name: displayName",
        "bio"
    ):
        if required not in client and required not in html:
            errors.append(f"récupération e-mail / édition du profil incomplète : {required}")
    if 'id="pb-cloud-forgot-password"' not in html:
        errors.append("bouton Mot de passe oublié absent")
    if 'id="pb-cloud-recovery-exit"' not in html:
        errors.append("bouton de sortie du mode récupération absent")
    if 'id="pb-cloud-profile-form"' not in html:
        errors.append("formulaire de modification du profil absent")
    if 'id="pb-cloud-login-password" type="password" autocomplete="current-password" required>' not in html:
        errors.append("connexion historique des membres restreinte par longueur locale")

    if 'id="pb-cloud-login-password" type="password" autocomplete="current-password" required>' not in html:
        errors.append("connexion bloquée par une limite locale de longueur de mot de passe")
    for table in ("profiles", "themes", "entries", "votes"):
        if f'.from("{table}")' not in client:
            errors.append(f"table {table} non utilisée par le client")
    if "escapeHTML(entry.body)" not in client:
        errors.append("texte de punchline non échappé avant affichage")
    if 'aria-live="polite"' not in html:
        errors.append("messages d’état accessibles (aria-live) absents")

    for table in ("profile_contacts", "account_consents"):
        if f'.from("{table}")' not in client:
            errors.append(f"table privée {table} non utilisée par le client")

    for required in ("signInWithOtp", "verifyOtp", "normalizeE164", "PRIVACY_POLICY_VERSION", "recordPrivacyConsent"):
        if required not in client:
            errors.append(f"fonction de compte international / consentement manquante : {required}")

    if (
        "renderProtectedNavigation" not in client
        or "window.PunchiBattleAuth = { isAuthenticated: unlocked }" not in client
        or "const unlocked = Boolean(currentUser && privacyAccepted && profileReady)" not in client
        or 'button.setAttribute("aria-disabled", unlocked ? "false" : "true")' not in client
    ):
        errors.append("verrouillage réel des menus avant inscription / consentement manquant")
    for view in ("arena", "participate", "ranking", "profile", "settings"):
        pattern = re.compile(
            r'<button(?=[^>]*data-pb-view="' + re.escape(view) + r'")'
            r'(?=[^>]*aria-disabled="true")[^>]*>'
        )
        if not pattern.search(html):
            errors.append(f"menu membre non verrouillé par défaut : {view}")
    if "pb-cloud-phone-privacy-consent" not in html or "pb-cloud-privacy-consent" not in html:
        errors.append("acceptation de la politique requise à l’inscription manquante")
    if "pb-cloud-existing-consent" not in html:
        errors.append("renouvellement du consentement pour les comptes existants manquant")
    if "politique-confidentialite.html" not in html:
        errors.append("lien vers la politique de confidentialité absent")
    for required in (
        'id="pb-cloud-member-nav"',
        'data-pb-view="arena"',
        'data-pb-view="participate"',
        'data-pb-view="ranking"',
        'data-pb-view="profile"',
        'data-pb-view="settings"',
        'id="pb-cloud-view-arena"',
        'id="pb-cloud-view-participate"',
        'id="pb-cloud-view-ranking"',
        'id="pb-cloud-view-profile"',
        'id="pb-cloud-view-settings"',
        'id="pb-cloud-leaderboard"',
        'id="pb-cloud-profile-submissions"',
    ):
        if required not in html:
            errors.append(f"menu membre / écran distinct manquant : {required}")

    if '.from("member_leaderboard")' not in client or "function renderCloudLeaderboard" not in client:
        errors.append("classement non relié à la vue PostgreSQL membre")
    if "data-pb-view-panel" not in html or "function showMemberView" not in client:
        errors.append("navigation réelle entre les écrans membre manquante")
    if 'id="pb-cloud-auth-tabs"' not in html or "function setAuthMode" not in client:
        errors.append("séparation des écrans connexion / inscription manquante")
    # The old mock dashboard must be removed, not merely hidden with CSS.
    legacy_markers = ("<!-- HEADER -->", "const punchlines = [", "const leaderboard = [", 'id="section-home"', "function saveDemoState")
    present_legacy = [marker for marker in legacy_markers if marker in html]
    if present_legacy:
        errors.append("ancienne interface de démonstration encore présente : " + ", ".join(present_legacy))
    if "pb-premium-hero" not in html or "pb-site-footer" not in html:
        errors.append("nouvelle expérience publique Punchi Battle incomplète")
    if ".from(\"member_leaderboard\")" not in client or "rank_number" not in client:
        errors.append("classement et rang individuel non reliés à PostgreSQL")
    if "recordPrivacyConsent(user)" not in client or "account_consents" not in client:
        errors.append("enregistrement du consentement versionné manquant")

    if 'id="pb-cloud-moderation-link"' not in html or 'href="moderation/"' not in html:
        errors.append("point d'entrée vers l'espace de modération manquant")
    if 'const moderationLink = $("pb-cloud-moderation-link")' not in client:
        errors.append("référence DOM du lien de modération manquante")
    if 'supabase.rpc("is_moderator")' not in client or "syncModeratorAccessLink" not in client:
        errors.append("contrôle du rôle de modération côté serveur manquant")

    if '<title>Modération · Punchi Battle</title>' not in moderation_html:
        errors.append("titre de la page de modération manquant")
    for required in (
        'id="access-denied"',
        'id="moderation-app"',
        'id="theme-form"',
        'id="theme-list"',
        'id="entry-queue"',
        'id="comment-queue"',
        'id="report-queue"',
        'id="sign-out"',
    ):
        if required not in moderation_html:
            errors.append(f"interface de modération incomplète : {required}")
    for required in (
        'supabase.rpc("is_moderator")',
        '.from("themes")',
        '.from("entries")',
        '.from("comments")',
        '.from("reports")',
        'async function requireModerator',
        'function el(tag, className, text)',
        'node.textContent = String(text)',
    ):
        if required not in moderation_client:
            errors.append(f"client de modération incomplet ou non échappé : {required}")
    if "innerHTML" in moderation_client:
        errors.append("le client de modération ne doit pas injecter de contenu avec innerHTML")

    form_checker = FormNestingChecker()
    form_checker.feed(html)
    form_checker.finish()
    errors.extend(form_checker.errors)

    if not (ROOT / "politique-confidentialite.html").is_file():
        errors.append("page de politique de confidentialité manquante")
    if "PRIVACY_POLICY_VERSION = \"PB-PRIVACY-2026-11-V1\"" not in client:
        errors.append("version de politique de confidentialité non définie")
    if "pb-cloud-member-content" not in html or "id=\"pb-cloud-member-content\" hidden" not in html:
        errors.append("contenu des menus non masqué par défaut")
    if "pb-cloud-phone-auth-area" not in html or "id=\"pb-cloud-phone-auth-area\"" not in html:
        errors.append("zone de connexion téléphonique non isolée pour son masquage")
    if "pb-cloud-phone-auth-area" not in html or "id=\"pb-cloud-phone-auth-area\"" not in html:
        errors.append("zone de connexion téléphonique non isolée pour son masquage")
    if 'id="pb-cloud-phone-country"' not in html or 'value="+242" selected' not in html:
        errors.append("indicatif Congo prioritaire dans l’inscription SMS manquant")
    if "normalizeE164" not in client or "rawPhone.startsWith(\"+\")" not in client:
        errors.append("saisie internationale E.164 avec indicatif local manquante")
    if "profile_contacts" in html:
        errors.append("les coordonnées privées ne doivent pas être injectées comme données littérales dans le HTML")


    # Email confirmation must be a six-to-eight digit OTP, never a single-use browser link.
    email_template = ROOT / "supabase" / "templates" / "confirmation.html"
    if 'const APP_PUBLIC_URL = "https://kkamako69-source.github.io/punchi-battle/";' not in client:
        errors.append("URL publique officielle non définie pour Supabase Auth")
    if "return APP_PUBLIC_URL;" not in client or re.search(r"function redirectUrl\(\)\s*\{[^}]*window\.location", client):
        errors.append("la redirection Auth dépend encore de l’adresse du navigateur")
    for required_id in ("pb-cloud-email-confirmation", "pb-cloud-email-verify", "pb-cloud-confirm-email", "pb-cloud-confirm-code", "pb-cloud-resend-email-code", "pb-cloud-open-email-verify"):
        if 'id="' + required_id + '"' not in html:
            errors.append("parcours de confirmation e-mail absent : " + required_id)
    for required in ('supabase.auth.verifyOtp({ email, token, type: "email" })', "supabase.auth.resend({", 'type: "signup"', "pendingEmailConfirmation"):
        if required not in client:
            errors.append("confirmation e-mail OTP incomplète : " + required)
    if not email_template.is_file():
        errors.append("modèle d’e-mail de confirmation OTP absent")
    else:
        template = email_template.read_text(encoding="utf-8")
        if "{{ .Token }}" not in template or "{{ .ConfirmationURL }}" in template:
            errors.append("le modèle doit afficher le code {{ .Token }} sans lien à usage unique")

    if 'href="punchi-experience.css"' not in html:
        errors.append("feuille de style de l'expérience produit absente")
    experience_css_path = ROOT / "punchi-experience.css"
    if not experience_css_path.is_file():
        errors.append("fichier punchi-experience.css manquant")
    else:
        experience_css = experience_css_path.read_text(encoding="utf-8")
        if "#pb-cloud ~ header" in experience_css or "#pb-cloud ~ main" in experience_css:
            errors.append("masquage CSS de l'ancienne maquette encore présent : le HTML doit être nettoyé")
        if ".pb-premium-hero" not in experience_css or ".pb-site-footer" not in experience_css:
            errors.append("styles de la nouvelle entrée publique incomplets")
    legacy_markers = ("<!-- HEADER -->", "const punchlines = [", "const leaderboard = [", 'id="section-home"', "function saveDemoState")
    if any(marker in html for marker in legacy_markers):
        errors.append("ancienne interface de démonstration encore présente dans index.html")
    if '<base target="_blank">' in html:
        errors.append("cible _blank globale : les navigations internes ne doivent pas s'ouvrir dans un nouvel onglet")

    if errors:
        for error in errors:
            fail(error)
        return 1

    print(
        "OK : "
        + str(len(referenced_ids))
        + " références DOM résolues, version Supabase épinglée, clé publique uniquement, "
        + "authentification et échappement des contenus vérifiés."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
