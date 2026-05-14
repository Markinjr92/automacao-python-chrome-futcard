"""
Automação FutebolCard: conecta ao Chrome JÁ ABERTO (fila/login preservados),
clica em Comprar e repete até sair do erro Bad Gateway.
"""

import subprocess
import sys
import time
import urllib.error
import urllib.request
import winsound
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, WebDriverException

# --- Configuração ---
EVENTO_ID = "36979"
INTERVALO_ENTRE_TENTATIVAS = 2
TIMEOUT_PAGINA = 15

# Conecta ao Chrome aberto — não fecha o navegador nem perde a fila.
MODO = "conectar"  # "conectar" = Chrome já aberto | "abrir" = abre Chrome novo
DEBUG_PORT = 9222
FECHAR_CHROME_AO_SAIR = False  # nunca True no modo "conectar"


def porta_debug_ativa(porta: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/json/version", timeout=2):
            return True
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def copiar_js_para_clipboard(caminho: Path) -> None:
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            f"Get-Content -Raw -LiteralPath '{caminho}' | Set-Clipboard",
        ],
        check=True,
    )


def instrucoes_modo_console(porta: int) -> None:
    js_path = Path(__file__).with_name("colar_no_console.js")
    if not js_path.is_file():
        print(f"Arquivo não encontrado: {js_path}")
        sys.exit(1)

    try:
        copiar_js_para_clipboard(js_path)
        copiado = True
    except (subprocess.CalledProcessError, OSError):
        copiado = False

    print(f"Chrome sem depuração na porta {porta} - Python não consegue conectar nesta sessão.")
    print("Use o modo navegador (funciona com a fila aberta, sem fechar o Chrome):\n")
    print("  1. Instale Tampermonkey e o script futebolcard.user.js (uma vez).")
    print("     Tampermonkey > Criar novo script > cole futebolcard.user.js > Salvar.")
    print("  2. No Chrome, abra a aba do FutebolCard (pagina com Comprar).")
    print("  3. F12 > Console > cole colar_no_console.js (Ctrl+V) > Enter.")
    if copiado:
        print("     (colar_no_console.js copiado para a area de transferencia)")
    else:
        print(f"     Arquivo: {js_path}")
    print("\nO Tampermonkey mantem o loop entre paginas (www e brasil). Ctrl+C no console nao para; use pararFutcard().")
    sys.exit(0)


def criar_driver_conectado(porta: int) -> webdriver.Chrome:
    options = Options()
    options.add_experimental_option("debuggerAddress", f"127.0.0.1:{porta}")
    return webdriver.Chrome(options=options)


def criar_driver_novo() -> webdriver.Chrome:
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--remote-debugging-port=9222")
    return webdriver.Chrome(options=options)


def selecionar_aba_futebolcard(driver: webdriver.Chrome) -> None:
    alvo = None
    for handle in driver.window_handles:
        driver.switch_to.window(handle)
        try:
            if "futebolcard" in driver.current_url.lower():
                alvo = handle
                break
        except WebDriverException:
            continue

    if alvo:
        driver.switch_to.window(alvo)
        print(f"Aba ativa: {driver.current_url}")
    else:
        print("Nenhuma aba futebolcard encontrada; usando a aba atual.")
        print(f"URL atual: {driver.current_url}")


def localizar_botao_comprar(driver: webdriver.Chrome):
    seletores = [
        (By.XPATH, f"//a[contains(@onclick, 'item_id') and contains(@onclick, '{EVENTO_ID}')]"),
        (By.XPATH, f"//*[contains(@onclick, '{EVENTO_ID}') and contains(., 'Comprar')]"),
        (By.XPATH, "//a[contains(@class, 'btn') and normalize-space()='Comprar']"),
    ]
    for by, valor in seletores:
        try:
            return WebDriverWait(driver, 10).until(EC.element_to_be_clickable((by, valor)))
        except TimeoutException:
            continue
    raise TimeoutException(f"Botão Comprar do evento {EVENTO_ID} não encontrado.")


def pagina_bad_gateway(driver: webdriver.Chrome) -> bool:
    texto = driver.page_source.lower()
    titulo = (driver.title or "").lower()
    return (
        "bad gateway" in texto
        or "error code 502" in texto
        or "bad gateway" in titulo
    )


def alerta_sucesso():
    for _ in range(5):
        winsound.Beep(1000, 400)
        time.sleep(0.15)
    winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)


def main():
    driver = None
    tentativa = 0
    conectado = MODO == "conectar"

    try:
        if conectado:
            print(f"Conectando ao Chrome aberto (porta {DEBUG_PORT})...")
            print("O navegador NÃO será fechado — sua fila/sessão é preservada.\n")
            if not porta_debug_ativa(DEBUG_PORT):
                instrucoes_modo_console(DEBUG_PORT)
            driver = criar_driver_conectado(DEBUG_PORT)
            selecionar_aba_futebolcard(driver)
        else:
            print("Abrindo novo Chrome com depuração remota na porta 9222...")
            driver = criar_driver_novo()
            driver.get("https://brasil.futebolcard.com/")

        print(f"Aguardando botão Comprar (evento {EVENTO_ID}). Ctrl+C para cancelar.\n")

        while True:
            tentativa += 1
            print(f"Tentativa {tentativa}: clicando em Comprar...")

            botao = localizar_botao_comprar(driver)
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", botao)
            time.sleep(0.3)
            botao.click()

            time.sleep(1)
            try:
                WebDriverWait(driver, TIMEOUT_PAGINA).until(
                    lambda d: d.execute_script("return document.readyState") == "complete"
                )
            except TimeoutException:
                pass

            print(f"  URL atual: {driver.current_url}")

            if pagina_bad_gateway(driver):
                print("  Bad Gateway detectado. Voltando e tentando de novo...")
                driver.back()
                time.sleep(INTERVALO_ENTRE_TENTATIVAS)
                continue

            print("\nPágina diferente de Bad Gateway — provável sucesso!")
            alerta_sucesso()
            print("Alerta sonoro emitido. Script encerrado; o Chrome continua aberto.")
            break

    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário.")
    except Exception as exc:
        print(f"\nErro: {exc}")
        sys.exit(1)
    finally:
        if driver and not conectado and FECHAR_CHROME_AO_SAIR:
            driver.quit()


if __name__ == "__main__":
    main()
