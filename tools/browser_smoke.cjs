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

    console.log(
      "OK : démarrage navigateur mobile, aucun plantage JS, aucun débordement horizontal, " +
      "onglets Connexion/Inscription et écran OTP accessibles. Aucun compte ni e-mail créé."
    );
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error("ÉCHEC du test navigateur Punchi Battle :", error);
  process.exitCode = 1;
});
