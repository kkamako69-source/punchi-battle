#!/usr/bin/env python3
"""Repository quality review: fast, dependency-free checks for static apps and archives."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "quality-config.json"
SKIP_DIRS = {".git", ".github", "node_modules", "vendor", ".venv", "__pycache__", "dist", "build"}
RUNTIME_SUFFIXES = {".html", ".js", ".mjs", ".cjs", ".css"}
SECRET_PATTERNS = [
    (re.compile(r"sb_secret_[A-Za-z0-9_-]{12,}|service_role|SUPABASE_SERVICE_ROLE_KEY", re.I), "clé ou rôle privilégié Supabase détecté dans le code client"),
    (re.compile(r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----"), "clé privée détectée dans le code"),
    (re.compile(r"your_jwt_secret|jwt_secret\s*[:=]\s*['\"][^'\"]{8,}['\"]", re.I), "secret JWT codé en dur détecté"),
]
LOCALHOST = re.compile(r"https?://(?:localhost|127\.0\.0\.1|0\.0\.0\.0)(?::\d+)?", re.I)


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.images_without_alt = 0
        self.blank_links_without_rel = 0
        self.local_refs: list[str] = []
        self.html_lang = False
        self.title_seen = False
        self.title_text = ""

    def handle_starttag(self, tag: str, attrs) -> None:
        values = dict(attrs)
        tag = tag.lower()
        if tag == "html":
            self.html_lang = bool(values.get("lang", "").strip())
        if tag == "title":
            self.title_seen = True
        if values.get("id"):
            self.ids.append(values["id"])
        if tag == "img" and "alt" not in values:
            self.images_without_alt += 1
        if tag == "a" and values.get("target", "").lower() == "_blank":
            rel = set((values.get("rel") or "").lower().split())
            if not {"noopener", "noreferrer"}.issubset(rel):
                self.blank_links_without_rel += 1
        for attribute in ("href", "src", "poster"):
            value = (values.get(attribute) or "").strip()
            if value:
                self.local_refs.append(value)

    def handle_data(self, data: str) -> None:
        if self.title_seen:
            self.title_text += data


def source_files() -> list[Path]:
    found: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix.lower() in RUNTIME_SUFFIXES and path.relative_to(ROOT).parts[0] not in {"tools", "tests"}:
            found.append(path)
    return sorted(found)


def add(items: list[dict], severity: str, path: str, message: str) -> None:
    items.append({"severity": severity, "path": path, "message": message})


def inspect_html(path: Path, errors: list[dict], warnings: list[dict]) -> None:
    relative = path.relative_to(ROOT).as_posix()
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        add(warnings, "warning", relative, "fichier HTML non UTF-8 ignoré")
        return
    if "<!doctype html" not in raw[:2048].lower():
        add(warnings, "warning", relative, "fragment HTML : contrôles complets ignorés")
        return
    parser = PageParser()
    try:
        parser.feed(raw)
        parser.close()
    except Exception as exc:
        add(errors, "error", relative, f"analyse HTML impossible : {exc}")
        return

    if not parser.html_lang:
        add(errors, "error", relative, "attribut lang manquant sur <html>")
    if not parser.title_text.strip():
        add(errors, "error", relative, "<title> manquant ou vide")
    duplicates = sorted(key for key, count in Counter(parser.ids).items() if count > 1)
    if duplicates:
        add(errors, "error", relative, "identifiants HTML dupliqués : " + ", ".join(duplicates))
    if parser.images_without_alt:
        add(warnings, "warning", relative, f"{parser.images_without_alt} image(s) sans attribut alt")
    if parser.blank_links_without_rel:
        add(warnings, "warning", relative, f"{parser.blank_links_without_rel} lien(s) target=_blank sans rel=noopener noreferrer")

    ids = set(parser.ids)
    for ref in parser.local_refs:
        parsed = urlsplit(ref)
        if parsed.scheme or parsed.netloc or ref.startswith(("#", "data:", "mailto:", "tel:", "javascript:")):
            if ref.startswith("#") and unquote(ref[1:]) and unquote(ref[1:]) not in ids:
                add(warnings, "warning", relative, f"ancre interne introuvable : {ref}")
            continue
        local_path = unquote(parsed.path)
        if not local_path:
            continue
        target = (path.parent / local_path).resolve()
        try:
            target.relative_to(ROOT)
        except ValueError:
            add(errors, "error", relative, f"référence locale sortant du dépôt : {ref}")
            continue
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            add(warnings, "warning", relative, f"ressource locale introuvable : {ref}")
        elif parsed.fragment and target == path and unquote(parsed.fragment) not in ids:
            add(warnings, "warning", relative, f"ancre interne introuvable : {ref}")


def run_review() -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []
    if not CONFIG.is_file():
        add(errors, "error", "quality-config.json", "fichier de configuration qualité absent")
        config: dict = {}
    else:
        try:
            config = json.loads(CONFIG.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            add(errors, "error", "quality-config.json", f"configuration illisible : {exc}")
            config = {}

    mode = config.get("mode", "website")
    for required in config.get("required_files", []):
        if not (ROOT / required).is_file():
            add(errors, "error", required, "fichier requis manquant")

    files = source_files()
    html_files = [path for path in files if path.suffix.lower() == ".html"]
    for path in html_files:
        inspect_html(path, errors, warnings)

    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for pattern, message in SECRET_PATTERNS:
            if pattern.search(text):
                add(errors, "error", relative, message)
        if LOCALHOST.search(text):
            add(errors, "error", relative, "URL localhost détectée dans un fichier applicatif : utiliser une URL publique ou une configuration locale isolée")
        if re.search(r"\beval\s*\(|\bnew\s+Function\s*\(", text):
            add(warnings, "warning", relative, "construction ou exécution dynamique de JavaScript à examiner")
        if "document.write(" in text:
            add(warnings, "warning", relative, "document.write() détecté ; préférer des mises à jour DOM sûres")

    # Punchi Battle authentication contract: keep this check explicit and strict.
    client_path = ROOT / "supabase.js"
    html_path = ROOT / "index.html"
    template_path = ROOT / "supabase" / "templates" / "confirmation.html"
    if client_path.is_file() and html_path.is_file():
        client = client_path.read_text(encoding="utf-8")
        html = html_path.read_text(encoding="utf-8")
        if "APP_PUBLIC_URL" not in client or "return APP_PUBLIC_URL;" not in client:
            add(errors, "error", "supabase.js", "redirection Auth non verrouillée sur l’URL publique canonique")
        redirect_function = re.search(r"function redirectUrl\(\)\s*\{[^}]*\}", client, re.S)
        if redirect_function and "window.location.href" in redirect_function.group(0):
            add(errors, "error", "supabase.js", "la redirection Auth dépend encore de l’adresse locale du navigateur")
        for marker in ("pb-cloud-email-confirmation", "pb-cloud-email-verify", "pb-cloud-confirm-code", "pb-cloud-resend-email-code"):
            if marker not in html:
                add(errors, "error", "index.html", f"parcours OTP d’e-mail incomplet : {marker}")
        if 'type: "email"' not in client or "supabase.auth.verifyOtp" not in client:
            add(errors, "error", "supabase.js", "vérification du code e-mail Supabase manquante")
        if 'type: "signup"' not in client or "supabase.auth.resend" not in client:
            add(errors, "error", "supabase.js", "renvoi du code de confirmation e-mail manquant")
        if template_path.is_file():
            template = template_path.read_text(encoding="utf-8")
            if "{{ .Token }}" not in template or "{{ .ConfirmationURL }}" in template:
                add(errors, "error", "supabase/templates/confirmation.html", "le modèle doit utiliser le code {{ .Token }} sans lien à usage unique")
        else:
            add(errors, "error", "supabase/templates/confirmation.html", "modèle de confirmation OTP absent")

    if mode == "reserved" and html_files:
        add(warnings, "warning", ".", "dépôt réservé contenant des pages HTML ; confirmer son rôle avant publication")
    if mode == "archive" and html_files:
        add(warnings, "warning", ".", "archive historique : ne pas utiliser pour collecter de vrais comptes ou mots de passe")

    for item in config.get("external_setup_required", []):
        add(warnings, "manual", "configuration externe", item)

    add(warnings, "manual", "portée du contrôle", "analyse statique uniquement : vérifier aussi le rendu navigateur, les parcours réels et les services externes avant une mise en production")

    return {
        "repository": ROOT.name,
        "mode": mode,
        "files_scanned": len(files),
        "html_pages_scanned": len(html_files),
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "errors": len(errors),
            "warnings_and_manual_actions": len(warnings),
            "result": "FAIL" if errors else "PASS_WITH_REVIEW" if warnings else "PASS",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Contrôle qualité professionnel du dépôt.")
    parser.add_argument("--json", dest="json_path", help="écrit un rapport JSON à cet emplacement")
    args = parser.parse_args()
    report = run_review()
    print(f"Revue qualité · {report['repository']} · mode {report['mode']}")
    print(f"{report['files_scanned']} fichier(s) applicatif(s), {report['html_pages_scanned']} page(s) HTML")
    for item in report["errors"]:
        print(f"ERREUR [{item['path']}] {item['message']}")
    for item in report["warnings"]:
        print(f"À EXAMINER [{item['path']}] {item['message']}")
    print("Résultat :", report["summary"]["result"])
    if args.json_path:
        target = Path(args.json_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Rapport JSON :", target)
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
