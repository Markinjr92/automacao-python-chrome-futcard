// ==UserScript==
// @name         FutebolCard - Auto Comprar (loop Bad Gateway)
// @namespace    futebolcard-local
// @version      1.3
// @description  Clica em Comprar, volta no 502 e repete em qualquer pagina do site
// @match        *://*.futebolcard.com/*
// @match        *://futebolcard.com/*
// @grant        none
// @run-at       document-idle
// @inject-into  page
// ==/UserScript==

(function () {
  "use strict";

  if (window.__futcardUserscriptLoaded) return;
  window.__futcardUserscriptLoaded = true;

  const EVENTO_ID = "36979";
  const COOKIE_KEY = "futcard_loop";
  const LOCK_KEY = "futcard_lock";

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function setCookie(name, value, maxAgeSec) {
    const extra = value === "" ? "max-age=0" : `max-age=${maxAgeSec}`;
    document.cookie = `${name}=${encodeURIComponent(value)}; path=/; domain=.futebolcard.com; ${extra}; SameSite=Lax`;
  }

  function getCookie(name) {
    const m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
    return m ? decodeURIComponent(m[1]) : null;
  }

  function getState() {
    try {
      return JSON.parse(getCookie(COOKIE_KEY) || "null");
    } catch {
      return null;
    }
  }

  function isBadGateway() {
    const t = (document.body?.innerText || "").toLowerCase();
    const title = (document.title || "").toLowerCase();
    return (
      t.includes("bad gateway") ||
      t.includes("error code 502") ||
      title.includes("bad gateway")
    );
  }

  function findBtn() {
    return (
      document.querySelector(`a[onclick*="${EVENTO_ID}"]`) ||
      [...document.querySelectorAll("a")].find((a) =>
        String(a.getAttribute("onclick") || "").includes(EVENTO_ID)
      )
    );
  }

  async function beep() {
    try {
      const ctx = new AudioContext();
      for (let i = 0; i < 8; i++) {
        const o = ctx.createOscillator();
        const g = ctx.createGain();
        o.type = "sine";
        o.frequency.value = 1000;
        g.gain.value = 0.3;
        o.connect(g);
        g.connect(ctx.destination);
        o.start();
        await sleep(350);
        o.stop();
        await sleep(200);
      }
    } catch {
      console.log("[FutebolCard] Sucesso! Ative o som do navegador se nao ouviu bip.");
    }
  }

  async function sucesso() {
    setCookie(COOKIE_KEY, "", 0);
    setCookie(LOCK_KEY, "", 0);
    console.log("[FutebolCard] Pagina OK:", location.href);
    await beep();
    alert("Saiu do Bad Gateway! Verifique a pagina e continue a compra.");
  }

  function parar() {
    setCookie(COOKIE_KEY, "", 0);
    setCookie(LOCK_KEY, "", 0);
    console.log("[FutebolCard] Automacao parada.");
  }

  async function tick() {
    const state = getState();
    if (!state?.active) return;

    const lock = Number(getCookie(LOCK_KEY) || 0);
    if (lock && Date.now() - lock < 2500) return;
    setCookie(LOCK_KEY, String(Date.now()), 3600);

    await sleep(1200);

    if (!getState()?.active) return;

    if (isBadGateway()) {
      console.log("[FutebolCard] Bad Gateway - voltando...");
      history.back();
      return;
    }

    const naCompra =
      location.pathname.includes("/buy/sector") &&
      location.search.includes(`event=${EVENTO_ID}`);

    if (naCompra) {
      await sucesso();
      return;
    }

    const btn = findBtn();
    if (btn) {
      const st = getState();
      st.tentativa = (st.tentativa || 0) + 1;
      setCookie(COOKIE_KEY, JSON.stringify(st), 3600);
      console.log("[FutebolCard] Tentativa", st.tentativa, "- clicando Comprar...");
      btn.scrollIntoView({ block: "center" });
      await sleep(300);
      btn.click();
      return;
    }

    console.log("[FutebolCard] Aguardando botao Comprar ou pagina de compra...");
  }

  function iniciar() {
    setCookie(COOKIE_KEY, JSON.stringify({ active: true, tentativa: 0 }), 3600);
    setCookie(LOCK_KEY, "", 0);
    console.log("[FutebolCard] Automacao iniciada. Para parar: pararFutcard()");
    tick();
  }

  window.iniciarFutcard = iniciar;
  window.pararFutcard = parar;

  document.documentElement.setAttribute("data-futcard-loaded", "1");

  const observer = new MutationObserver(() => {
    const cmd = document.documentElement.getAttribute("data-futcard-cmd");
    if (!cmd) return;
    document.documentElement.removeAttribute("data-futcard-cmd");
    if (cmd === "start") iniciar();
    if (cmd === "stop") parar();
  });
  observer.observe(document.documentElement, { attributes: true });

  console.log("[FutebolCard] Userscript ativo em", location.href);

  if (getState()?.active) {
    console.log("[FutebolCard] Retomando automacao nesta pagina...");
    tick();
  }
})();
