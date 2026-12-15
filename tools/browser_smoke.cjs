#!/usr/bin/env node
"use strict";

// Mobile browser smoke test for the public Punchi Battle entry and auth screens.
// It deliberately does not create an account, send an email, or write production data.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

const baseUrl = process.env.PUNCHI_BASE_URL || "http://127.0.0.1:4173/";

(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const context = await browser.newContext({
      viewport: { width: 390, height: 844 },
      isMobile: true,
      hasTouch: true,
    });
    const page = await context.newPage();
    const pageErrors = [];
    const startupErrors = [];

    page.on("pageerror", (error) => pageErrors.push(error.message));
    page.on("console", (message) => {
      if (
        message.type() === "error" &&
        /Punchi Battle initialization error|ReferenceError|is not defined/.test(message.text())
      ) {
        startupErrors.push(message.text());
      }
    });

    const response = await page.goto(baseUrl, {
      waitUntil: "domcontentloaded",
      timeout: 60_000,
    });
    assert(response && response.ok(), "La page Punchi Battle n'a pas répondu avec succès.");
    await page.locator("#pb-cloud-title").waitFor({ state: "visible" });
    assert(await page.locator(".pb-premium-hero").isVisible(), "La vitrine publique de Punchi Battle doit être visible.");
    for (const selector of ["#pb-public-how", "#pb-public-themes", "#pb-public-rules"]) {
      assert(await page.locator(selector).isVisible(), `La section publique ${selector} est absente.`);
    }
    assert.equal(await page.locator(".pb-theme-preview").count(), 6, "Les six thèmes préparés doivent être présentés.");
    assert(
      (await page.locator("#pb-public-now-title").innerText()).includes("La prochaine battle se prépare"),
      "Le statut public ne doit pas inventer des battles déjà ouvertes."
    );
    await page.locator("#pb-public-signup").click();
    assert(await page.locator("#pb-cloud-signup").isVisible(), "Le bouton public ne mène pas à l'inscription.");
    await page.waitForFunction(() => document.activeElement?.id === "pb-cloud-signup-username", null, { timeout: 5_000 });
    await page.locator("#pb-public-login").click();
    assert(await page.locator("#pb-cloud-login").isVisible(), "Le bouton public de connexion ne réouvre pas le formulaire de connexion.");
    await page.waitForFunction(() => document.activeElement?.id === "pb-cloud-login-email", null, { timeout: 5_000 });
    assert(await page.locator("#pb-cloud-member-content").isHidden(), "L'espace membre doit rester verrouillé sans session valide.");
    const experienceCss = await page.request.get(new URL("punchi-experience.css", baseUrl).toString());
    assert(experienceCss.ok(), "La nouvelle feuille de style Punchi n'est pas chargée.");
    assert.equal(await page.locator("body > header").count(), 0, "L'ancien en-tête de démonstration doit être supprimé.");
    assert.equal(await page.locator("body > main").count(), 0, "L'ancienne maquette de démonstration doit être supprimée.");
    assert.equal(await page.locator(".section-view, #section-home, #leaderboard-list").count(), 0, "Les vues et classements fictifs ne doivent plus exister.");
    const visibleProductCopy = await page.locator("body").innerText();
    for (const demoValue of ["LyricKiller", "12.4K", "Profil de démonstration", "350\nVictoires"]) {
      assert(!visibleProductCopy.includes(demoValue), `Donnée de démonstration encore visible : ${demoValue}`);
    }
    assert(await page.locator(".pb-premium-hero").isVisible(), "L'introduction produit n'est pas visible.");

    // Wait for Supabase session initialization to leave its initial loading state.
    await page.waitForFunction(
      () => {
        const status = document.querySelector("#pb-cloud-status");
        return status && !status.textContent.includes("Connexion sécurisée à la base de données");
      },
      null,
      { timeout: 30_000 }
    );

    const bodyText = await page.locator("body").innerText();
    assert(
      !bodyText.includes("passwordRecoveryPending is not defined"),
      "Le plantage passwordRecoveryPending est toujours présent."
    );
    assert(
      !bodyText.includes("Le service en ligne n’est pas disponible pour le moment."),
      "L'initialisation de l'application a échoué."
    );
    assert.deepEqual(pageErrors, [], "Erreur JavaScript non interceptée pendant l'initialisation.");
    assert.deepEqual(startupErrors, [], "Erreur de démarrage Supabase/JavaScript détectée.");

    const width = await page.evaluate(() => ({
      viewport: document.documentElement.clientWidth,
      content: document.documentElement.scrollWidth,
    }));
    assert(
      width.content <= width.viewport + 2,
      `Débordement horizontal mobile : contenu ${width.content}px pour une fenêtre ${width.viewport}px.`
    );


    await page.setViewportSize({ width: 320, height: 740 });
    const compactWidth = await page.evaluate(() => ({
      viewport: document.documentElement.clientWidth,
      content: document.documentElement.scrollWidth,
    }));
    assert(
      compactWidth.content <= compactWidth.viewport + 2,
      `Débordement à 320px : ${compactWidth.content}px pour ${compactWidth.viewport}px.`
    );
    await page.setViewportSize({ width: 390, height: 844 });
    await page.locator('#pb-cloud-auth-tabs [data-pb-auth-mode="signup"]').click();
    assert(await page.locator("#pb-cloud-signup").isVisible(), "L'écran d'inscription ne s'ouvre pas.");
    await page.locator('#pb-cloud-auth-tabs [data-pb-auth-mode="login"]').click();
    assert(await page.locator("#pb-cloud-login").isVisible(), "L'écran de connexion ne s'ouvre pas.");

    await page.locator("#pb-cloud-open-email-verify").click();
    assert(
      await page.locator("#pb-cloud-email-confirmation").isVisible(),
      "L'écran de saisie du code e-mail ne s'ouvre pas."
    );
    assert(
      await page.locator("#pb-cloud-confirm-code").isVisible(),
      "Le champ de code de confirmation e-mail n'est pas visible."
    );
    assert(
      await page.locator("#pb-cloud-moderation-link").isHidden(),
      "Le lien de modération ne doit pas être exposé à un visiteur non connecté."
    );

    const moderationUrl = new URL("moderation/", baseUrl).toString();
    const moderationResponse = await page.goto(moderationUrl, {
      waitUntil: "domcontentloaded",
      timeout: 60_000,
    });
    assert(moderationResponse && moderationResponse.ok(), "La page de modération ne répond pas.");
    await page.locator("#access-denied").waitFor({ state: "visible", timeout: 15_000 });
    assert(await page.locator("#moderation-app").isHidden(), "Un visiteur anonyme ne doit jamais voir le panneau de modération.");
    assert(
      (await page.locator("#access-message").innerText()).includes("Aucune session active"),
      "La page de modération doit indiquer clairement qu'une session est requise."
    );
    const moderationWidth = await page.evaluate(() => ({
      viewport: document.documentElement.clientWidth,
      content: document.documentElement.scrollWidth,
    }));
    assert(
      moderationWidth.content <= moderationWidth.viewport + 2,
      "La page de modération déborde horizontalement sur mobile."
    );
    assert.deepEqual(pageErrors, [], "Erreur JavaScript non interceptée dans la console de modération.");
    assert.deepEqual(startupErrors, [], "Erreur de démarrage détectée dans la console de modération.");

    console.log(
      "OK : démarrage navigateur mobile, aucun plantage JS, aucun débordement horizontal, " +
      "onglets Connexion/Inscription, écran OTP et refus d'accès anonyme à la modération accessibles. Aucun compte ni e-mail créé."
    );
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error("ÉCHEC du test navigateur Punchi Battle :", error);
  process.exitCode = 1;
});
