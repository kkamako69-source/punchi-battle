import { createClient } from "https://esm.sh/@supabase/supabase-js@2.119.2?bundle";

const SUPABASE_URL = "https://ppuhpuuuxohokuzfctpq.supabase.co";
const SUPABASE_PUBLISHABLE_KEY = "sb_publishable_L17EU-Fw8NBMjTY3dYgWmg_12B8Ty8V";
const supabase = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
  auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true }
});

const $ = (id) => document.getElementById(id);
const statusNode = $("connection-status");
const accessPanel = $("access-denied");
const accessMessage = $("access-message");
const app = $("moderation-app");
const signOutButton = $("sign-out");
const refreshButton = $("refresh-queues");

function message(node, text, kind = "info") {
  node.textContent = text;
  node.dataset.kind = kind;
  node.hidden = !text;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function emptyState(text) {
  return el("p", "empty", text);
}

function setBusy(button, busy) {
  if (busy) {
    button.disabled = true;
    button.dataset.originalText = button.textContent;
  } else {
    button.disabled = false;
    if (button.dataset.originalText) {
      button.textContent = button.dataset.originalText;
      delete button.dataset.originalText;
    }
  }
}

function slugify(value) {
  return String(value || "")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 60);
}

function formatDate(value) {
  if (!value) return "Non défini";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Date invalide";
  return new Intl.DateTimeFormat("fr-FR", { dateStyle: "medium", timeStyle: "short" }).format(date);
}

function datetimeValue(value) {
  if (!value) return null;
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) throw new Error("Une date de thème est invalide.");
  return date.toISOString();
}

function cardHeader(title, meta) {
  const top = el("div", "item-top");
  const left = document.createElement("div");
  left.append(el("div", "item-title", title));
  left.append(el("div", "item-meta", meta));
  top.append(left);
  return top;
}

function actionButton(label, action, id, tone = "button-secondary", extra = "") {
  const button = el("button", tone, label);
  button.type = "button";
  button.dataset.action = action;
  button.dataset.id = id;
  if (extra) button.dataset.value = extra;
  return button;
}

async function requireModerator() {
  const { data: sessionData, error: sessionError } = await supabase.auth.getSession();
  if (sessionError) throw sessionError;

  if (!sessionData.session?.user) {
    accessMessage.textContent = "Aucune session active. Connecte-toi sur Punchi Battle avec le compte autorisé, puis reviens sur cette page.";
    return false;
  }

  signOutButton.hidden = false;
  const { data, error } = await supabase.rpc("is_moderator");
  if (error) throw error;
  if (data !== true) {
    accessMessage.textContent = "Ton compte est connecté, mais aucun rôle de modération ne lui a été attribué. L’inscription membre ne donne jamais ces permissions.";
    return false;
  }
  return true;
}

async function loadThemes() {
  const { data, error } = await supabase
    .from("themes")
    .select("id, slug, title, description, is_active, opens_at, closes_at, created_at")
    .order("created_at", { ascending: false })
    .limit(100);
  if (error) throw error;

  const list = $("theme-list");
  list.replaceChildren();
  $("theme-count").textContent = String(data?.length || 0);
  if (!data?.length) {
    list.append(emptyState("Aucun thème enregistré."));
    return;
  }

  for (const theme of data) {
    const item = el("article", "item");
    const state = theme.is_active ? "Ouvert" : "Fermé";
    item.append(cardHeader(theme.title, "/" + theme.slug + " · Créé le " + formatDate(theme.created_at)));
    item.append(el("p", "item-body", theme.description || "Aucune consigne renseignée."));
    item.append(el("div", "item-meta", "État : " + state + " · Ouverture : " + formatDate(theme.opens_at) + " · Clôture : " + formatDate(theme.closes_at)));
    item.append(actionButton(
      theme.is_active ? "Fermer les participations" : "Ouvrir les participations",
      "toggle-theme",
      theme.id,
      theme.is_active ? "button-danger" : "button"
    ));
    list.append(item);
  }
}

async function loadEntries() {
  const { data, error } = await supabase
    .from("entries")
    .select("id, author_id, body, status, created_at, profiles!entries_author_id_fkey(username,display_name), themes!entries_theme_id_fkey(title)")
    .eq("status", "pending")
    .order("created_at", { ascending: true })
    .limit(100);
  if (error) throw error;

  const list = $("entry-queue");
  list.replaceChildren();
  $("entry-count").textContent = String(data?.length || 0);
  if (!data?.length) {
    list.append(emptyState("Aucune punchline en attente."));
    return;
  }

  for (const entry of data) {
    const profile = Array.isArray(entry.profiles) ? entry.profiles[0] : entry.profiles;
    const theme = Array.isArray(entry.themes) ? entry.themes[0] : entry.themes;
    const item = el("article", "item");
    item.append(cardHeader(
      profile?.display_name || profile?.username || "MC",
      "@" + (profile?.username || "mc") + " · " + (theme?.title || "Thème") + " · " + formatDate(entry.created_at)
    ));
    item.append(el("p", "item-body", entry.body));
    const actions = el("div", "actions");
    actions.append(actionButton("Publier", "entry-status", entry.id, "button", "published"));
    actions.append(actionButton("Masquer", "entry-status", entry.id, "button-danger", "hidden"));
    item.append(actions);
    list.append(item);
  }
}

async function loadComments() {
  const { data, error } = await supabase
    .from("comments")
    .select("id, entry_id, author_id, body, status, created_at, profiles!comments_author_id_fkey(username,display_name)")
    .eq("status", "pending")
    .order("created_at", { ascending: true })
    .limit(100);
  if (error) throw error;

  const parentEntryIds = [...new Set((data || []).map((comment) => comment.entry_id).filter(Boolean))];
  const parentEntriesResult = parentEntryIds.length
    ? await supabase.from("entries")
        .select("id, body, status, themes!entries_theme_id_fkey(title)")
        .in("id", parentEntryIds)
    : { data: [], error: null };
  if (parentEntriesResult.error) throw parentEntriesResult.error;
  const parentEntries = new Map((parentEntriesResult.data || []).map((entry) => [entry.id, entry]));

  const list = $("comment-queue");
  list.replaceChildren();
  $("comment-count").textContent = String(data?.length || 0);
  if (!data?.length) {
    list.append(emptyState("Aucun commentaire en attente."));
    return;
  }

  for (const comment of data) {
    const profile = Array.isArray(comment.profiles) ? comment.profiles[0] : comment.profiles;
    const item = el("article", "item");
    item.append(cardHeader(
      profile?.display_name || profile?.username || "Membre",
      "@" + (profile?.username || "membre") + " · " + formatDate(comment.created_at)
    ));
    item.append(el("p", "item-body", comment.body));
    const parentEntry = parentEntries.get(comment.entry_id);
    if (parentEntry) {
      const parentTheme = Array.isArray(parentEntry.themes) ? parentEntry.themes[0] : parentEntry.themes;
      item.append(el("div", "item-meta", "Sur la punchline · " + (parentTheme?.title || "Thème") + " · " + parentEntry.status));
      item.append(el("p", "item-body", parentEntry.body));
    } else {
      item.append(el("div", "item-meta", "Participation d’origine introuvable · " + comment.entry_id));
    }
    const actions = el("div", "actions");
    actions.append(actionButton("Publier", "comment-status", comment.id, "button", "published"));
    actions.append(actionButton("Masquer", "comment-status", comment.id, "button-danger", "hidden"));
    item.append(actions);
    list.append(item);
  }
}

async function loadReports() {
  const { data, error } = await supabase
    .from("reports")
    .select("id, target_type, target_id, category, details, status, created_at")
    .in("status", ["open", "reviewing"])
    .order("created_at", { ascending: true })
    .limit(100);
  if (error) throw error;

  const entryTargetIds = [...new Set((data || []).filter((report) => report.target_type === "entry").map((report) => report.target_id))];
  const commentTargetIds = [...new Set((data || []).filter((report) => report.target_type === "comment").map((report) => report.target_id))];
  const [entryTargetsResult, commentTargetsResult] = await Promise.all([
    entryTargetIds.length
      ? supabase.from("entries").select("id, body, status").in("id", entryTargetIds)
      : Promise.resolve({ data: [], error: null }),
    commentTargetIds.length
      ? supabase.from("comments").select("id, body, status, entry_id").in("id", commentTargetIds)
      : Promise.resolve({ data: [], error: null })
  ]);
  if (entryTargetsResult.error) throw entryTargetsResult.error;
  if (commentTargetsResult.error) throw commentTargetsResult.error;

  const commentParentIds = [...new Set((commentTargetsResult.data || []).map((comment) => comment.entry_id).filter(Boolean))];
  const commentParentsResult = commentParentIds.length
    ? await supabase.from("entries").select("id, body, status").in("id", commentParentIds)
    : { data: [], error: null };
  if (commentParentsResult.error) throw commentParentsResult.error;

  const entryTargets = new Map((entryTargetsResult.data || []).map((entry) => [entry.id, entry]));
  const commentTargets = new Map((commentTargetsResult.data || []).map((comment) => [comment.id, comment]));
  const commentParents = new Map((commentParentsResult.data || []).map((entry) => [entry.id, entry]));

  const list = $("report-queue");
  list.replaceChildren();
  $("report-count").textContent = String(data?.length || 0);
  if (!data?.length) {
    list.append(emptyState("Aucun signalement ouvert."));
    return;
  }

  for (const report of data) {
    const item = el("article", "item");
    item.append(cardHeader(
      report.category,
      report.target_type + " · " + report.status + " · " + formatDate(report.created_at)
    ));
    item.append(el("p", "item-body", report.details || "Aucun détail fourni."));
    let target = null;
    if (report.target_type === "entry") target = entryTargets.get(report.target_id) || null;
    if (report.target_type === "comment") target = commentTargets.get(report.target_id) || null;
    item.append(el("div", "item-meta", "Contenu signalé · " + (target?.status || "introuvable")));
    item.append(el("p", "item-body", target?.body || "Le contenu signalé est introuvable ou a été supprimé."));
    if (report.target_type === "comment" && target?.entry_id) {
      const parent = commentParents.get(target.entry_id);
      if (parent) {
        item.append(el("div", "item-meta", "Punchline d’origine · " + parent.status));
        item.append(el("p", "item-body", parent.body));
      }
    }
    const actions = el("div", "actions");
    if (report.status === "open") {
      actions.append(actionButton("Prendre en charge", "report-status", report.id, "button-secondary", "reviewing"));
    }
    actions.append(actionButton("Résolu", "report-status", report.id, "button", "resolved"));
    actions.append(actionButton("Classer sans suite", "report-status", report.id, "button-danger", "dismissed"));
    item.append(actions);
    list.append(item);
  }
}

async function refreshQueues() {
  const results = await Promise.allSettled([loadThemes(), loadEntries(), loadComments(), loadReports()]);
  const failed = results.filter((result) => result.status === "rejected");
  if (failed.length) {
    const reasons = failed.map((result) => result.reason?.message || "Erreur inconnue");
    message(statusNode, "Certaines files n’ont pas pu être chargées : " + reasons.join(" · "), "error");
  } else {
    message(statusNode, "Modération connectée · Les actions sont protégées par PostgreSQL.", "success");
  }
}

async function createTheme(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector('button[type="submit"]');
  setBusy(button, true);
  button.textContent = "Création…";
  message($("theme-form-status"), "", "info");

  try {
    const title = $("theme-title").value.trim();
    const slugRaw = $("theme-slug").value.trim();
    const slug = slugify(slugRaw || title);
    const description = $("theme-description").value.trim();
    const opensAt = datetimeValue($("theme-opens").value);
    const closesAt = datetimeValue($("theme-closes").value);
    const isActive = $("theme-active").checked;

    if (title.length < 2 || title.length > 80) throw new Error("Le titre doit contenir entre 2 et 80 caractères.");
    if (!/^[a-z0-9-]{2,60}$/.test(slug)) throw new Error("L’identifiant doit contenir 2 à 60 lettres, chiffres ou tirets.");
    if (description.length > 500) throw new Error("La consigne ne peut pas dépasser 500 caractères.");
    if (opensAt && closesAt && new Date(closesAt) <= new Date(opensAt)) {
      throw new Error("La clôture doit être postérieure à l’ouverture.");
    }

    const { error } = await supabase.from("themes").insert({
      slug, title, description, is_active: isActive, opens_at: opensAt, closes_at: closesAt
    });
    if (error) throw error;

    form.reset();
    message($("theme-form-status"), "Thème créé.", "success");
    await refreshQueues();
  } catch (error) {
    message($("theme-form-status"), error.message || "Impossible de créer le thème.", "error");
  } finally {
    setBusy(button, false);
  }
}

async function updateStatus(table, id, statusValue) {
  const { data, error } = await supabase
    .from(table)
    .update({ status: statusValue })
    .eq("id", id)
    .select("id")
    .maybeSingle();
  if (error) throw error;
  if (!data) throw new Error("Aucun changement enregistré. Vérifie les permissions ou l’état de la ligne.");
}

async function handleAction(event) {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const { action, id, value } = button.dataset;
  if (!id) return;
  setBusy(button, true);

  try {
    if (action === "toggle-theme") {
      const isCurrentlyActive = button.textContent.startsWith("Fermer");
      const { data, error } = await supabase
        .from("themes")
        .update({ is_active: !isCurrentlyActive })
        .eq("id", id)
        .select("id")
        .maybeSingle();
      if (error) throw error;
      if (!data) throw new Error("Aucun changement de thème enregistré.");
    } else if (action === "entry-status") {
      await updateStatus("entries", id, value || "published");
    } else if (action === "comment-status") {
      await updateStatus("comments", id, value || "published");
    } else if (action === "report-status") {
      await updateStatus("reports", id, value);
    }
    await refreshQueues();
  } catch (error) {
    message(statusNode, error.message || "Action impossible.", "error");
    setBusy(button, false);
  }
}

refreshButton.addEventListener("click", async () => {
  setBusy(refreshButton, true);
  refreshButton.textContent = "Actualisation…";
  try {
    await refreshQueues();
  } finally {
    setBusy(refreshButton, false);
  }
});

$("theme-form").addEventListener("submit", createTheme);
$("theme-list").addEventListener("click", handleAction);
$("entry-queue").addEventListener("click", handleAction);
$("comment-queue").addEventListener("click", handleAction);
$("report-queue").addEventListener("click", handleAction);

signOutButton.addEventListener("click", async () => {
  setBusy(signOutButton, true);
  try {
    const { error } = await supabase.auth.signOut();
    if (error) throw error;
    window.location.href = "../";
  } catch (error) {
    message(statusNode, error.message || "Déconnexion impossible.", "error");
    setBusy(signOutButton, false);
  }
});

async function initialize() {
  try {
    const authorized = await requireModerator();
    if (!authorized) {
      app.hidden = true;
      accessPanel.hidden = false;
      message(statusNode, "Accès restreint.", "error");
      return;
    }
    accessPanel.hidden = true;
    app.hidden = false;
    refreshButton.hidden = false;
    await refreshQueues();
  } catch (error) {
    app.hidden = true;
    accessPanel.hidden = false;
    accessMessage.textContent = error.message || "Impossible de vérifier les permissions.";
    message(statusNode, "Impossible de vérifier les droits de modération.", "error");
  }
}

void initialize();
