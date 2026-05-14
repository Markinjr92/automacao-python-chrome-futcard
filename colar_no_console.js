// Cole SOMENTE este arquivo no Console (F12).
// NAO cole futebolcard.user.js aqui - ele vai no Tampermonkey.

(function () {
  function tampermonkeyAtivo() {
    return document.documentElement.getAttribute("data-futcard-loaded") === "1";
  }

  function iniciarViaDom() {
    document.documentElement.setAttribute("data-futcard-cmd", "start");
  }

  if (typeof iniciarFutcard === "function") {
    iniciarFutcard();
    return;
  }

  if (tampermonkeyAtivo()) {
    iniciarViaDom();
    console.log("[FutebolCard] Comando enviado ao userscript.");
    return;
  }

  console.error(
    "[FutebolCard] Userscript NAO esta rodando nesta pagina.\n\n" +
      "IMPORTANTE: futebolcard.user.js NAO vai no Console.\n" +
      "Instale assim:\n" +
      "  1. Clique no icone do Tampermonkey\n" +
      "  2. 'Criar novo script' (ou Dashboard > editar script existente)\n" +
      "  3. Apague TUDO no editor e cole o conteudo de futebolcard.user.js\n" +
      "  4. Salve com Ctrl+S\n" +
      "  5. Recarregue esta pagina (F5)\n" +
      "  6. No Console digite: document.documentElement.getAttribute('data-futcard-loaded')\n" +
      "     Deve retornar '1'. Se retornar null, o Tampermonkey nao carregou o script.\n" +
      "  7. Cole este arquivo (colar_no_console.js) de novo"
  );
})();
