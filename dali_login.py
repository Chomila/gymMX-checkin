"""
Script de automatización para DALI - GymMX Check-in
Primera parte: Login en https://10.100.192.118/dali/header.faces
"""

import time
import urllib3
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Suprimir advertencias de SSL para IP interna
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DALI_URL = "https://10.100.192.118/dali/header.faces"


def crear_driver():
    """Configura el navegador Chrome con SSL desactivado (certificado auto-firmado)."""
    opciones = Options()
    opciones.add_argument("--ignore-certificate-errors")
    opciones.add_argument("--allow-running-insecure-content")
    opciones.add_argument("--ignore-ssl-errors=yes")
    opciones.add_argument("--disable-web-security")
    opciones.add_argument("--start-maximized")

    # Desactivar detección de automatización
    opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
    opciones.add_experimental_option("useAutomationExtension", False)

    driver = webdriver.Chrome(options=opciones)
    return driver


def login(driver, usuario: str, contrasena: str) -> bool:
    """
    Navega a DALI y realiza el login.

    Retorna True si el login fue exitoso, False si falló.
    """
    print(f"[+] Abriendo {DALI_URL} ...")
    driver.get(DALI_URL)

    wait = WebDriverWait(driver, 15)

    try:
        # Esperar a que cargue el formulario de login
        # Ajusta los selectores según los nombres reales de los campos en la app
        campo_usuario = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//input[@type='text' or @name='usuario' or @id='usuario' or contains(@id,'user')]")
            )
        )
        print("[+] Formulario de login encontrado.")
    except TimeoutException:
        print("[!] No se encontró el formulario de login. Capturando pantalla...")
        driver.save_screenshot("error_login_page.png")
        print("    Screenshot guardado: error_login_page.png")
        return False

    # Limpiar e ingresar usuario
    campo_usuario.clear()
    campo_usuario.send_keys(usuario)
    print(f"[+] Usuario ingresado: {usuario}")

    # Pequeña pausa natural
    time.sleep(0.5)

    # Buscar campo de contraseña
    try:
        campo_pass = driver.find_element(
            By.XPATH,
            "//input[@type='password' or @name='contrasena' or @id='contrasena' or contains(@id,'pass')]"
        )
        campo_pass.clear()
        campo_pass.send_keys(contrasena)
        print("[+] Contraseña ingresada.")
    except NoSuchElementException:
        print("[!] No se encontró el campo de contraseña.")
        driver.save_screenshot("error_password_field.png")
        return False

    time.sleep(0.5)

    # Buscar y hacer click en el botón de login
    try:
        boton_login = driver.find_element(
            By.XPATH,
            "//input[@type='submit' or @type='button'] | //button[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'entrar') or contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'login') or contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'ingresar') or contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'acceder')]"
        )
        boton_login.click()
        print("[+] Botón de login presionado.")
    except NoSuchElementException:
        print("[!] No se encontró el botón de login.")
        driver.save_screenshot("error_login_button.png")
        return False

    # Esperar a que la página cambie (señal de login exitoso)
    try:
        wait.until(EC.url_changes(DALI_URL))
        print(f"[+] Login exitoso. URL actual: {driver.current_url}")
        return True
    except TimeoutException:
        # La URL puede no cambiar en apps JSF, verificar por otro elemento
        print("[~] La URL no cambió. Verificando si el login fue exitoso...")
        try:
            # Buscar mensaje de error en la página
            error = driver.find_element(
                By.XPATH,
                "//*[contains(@class,'error') or contains(@class,'alert') or contains(text(),'incorrecto') or contains(text(),'inválido')]"
            )
            print(f"[!] Error de login detectado: {error.text}")
            return False
        except NoSuchElementException:
            print(f"[+] Sin mensajes de error. Asumiendo login exitoso. URL: {driver.current_url}")
            return True


def inspeccionar_pagina(driver):
    """
    Muestra información básica de la página actual.
    Útil para identificar los selectores correctos del formulario.
    """
    print("\n--- Inspección de página ---")
    print(f"URL: {driver.current_url}")
    print(f"Título: {driver.title}")

    # Listar todos los inputs visibles
    inputs = driver.find_elements(By.TAG_NAME, "input")
    print(f"\nInputs encontrados ({len(inputs)}):")
    for inp in inputs:
        tipo = inp.get_attribute("type") or "text"
        nombre = inp.get_attribute("name") or inp.get_attribute("id") or "(sin nombre)"
        print(f"  - type='{tipo}' name/id='{nombre}'")

    buttons = driver.find_elements(By.TAG_NAME, "button")
    print(f"\nBotones encontrados ({len(buttons)}):")
    for btn in buttons:
        print(f"  - text='{btn.text}' id='{btn.get_attribute('id')}'")
    print("----------------------------\n")


if __name__ == "__main__":
    import getpass

    print("=== DALI Login Script ===\n")
    usuario = input("Usuario: ")
    contrasena = getpass.getpass("Contraseña: ")

    driver = crear_driver()

    try:
        # Inspeccionar la página primero para confirmar selectores
        driver.get(DALI_URL)
        time.sleep(2)
        inspeccionar_pagina(driver)

        # Realizar login
        exito = login(driver, usuario, contrasena)

        if exito:
            print("\n[OK] Login completado. El navegador quedará abierto.")
            print("     Presiona Enter para cerrar el navegador...")
            input()
        else:
            print("\n[ERROR] Login falló. Revisa los selectores con la inspección de página.")
            input("Presiona Enter para cerrar...")
    finally:
        driver.quit()
        print("[+] Navegador cerrado.")
