"""
Helpers pour les tests E2E Selenium
Méthodes utilitaires pour améliorer la logique et la vitesse des tests
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException, TimeoutException
import json
import os
import sys

# Identifiants de test réels
TEST_USER_USERNAME = 'client_demo'
TEST_USER_PASSWORD = 'ClientDemo123!'
TEST_ADMIN_USERNAME = 'yvan'
TEST_ADMIN_PASSWORD = '5275'


def login_user(selenium, live_server_url, username, password, timeout=15):
    """
    Connecte un utilisateur via Selenium de manière fiable et rapide.
    Gère le formulaire Vue.js avec requête AJAX.
    
    Args:
        selenium: Instance WebDriver Selenium
        live_server_url: URL du serveur Django live
        username: Nom d'utilisateur
        password: Mot de passe
        timeout: Timeout en secondes (défaut: 15)
    
    Returns:
        bool: True si la connexion réussit, False sinon
    """
    try:
        # Aller sur la page de login
        selenium.get(f"{live_server_url}/customer/")
        
        # Attendre que la page se charge complètement (incluant Vue.js)
        WebDriverWait(selenium, timeout).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Attendre que Vue.js soit chargé (vérifier la présence de v-model ou Vue)
        try:
            WebDriverWait(selenium, 5).until(
                lambda driver: driver.execute_script("return typeof Vue !== 'undefined'") or
                              len(driver.find_elements(By.CSS_SELECTOR, '[v-model]')) > 0
            )
        except:
            # Si Vue.js n'est pas détecté, continuer quand même (peut être chargé différemment)
            pass
        
        # Attendre que les champs de formulaire soient présents et interactifs
        username_input = WebDriverWait(selenium, timeout).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        password_input = WebDriverWait(selenium, timeout).until(
            EC.presence_of_element_located((By.NAME, "password"))
        )
        
        # Attendre que les champs soient cliquables
        WebDriverWait(selenium, timeout).until(
            EC.element_to_be_clickable((By.NAME, "username"))
        )
        
        # Remplir le formulaire et déclencher les événements Vue.js
        # Vue.js utilise v-model, donc on doit déclencher les événements input
        username_input.clear()
        username_input.send_keys(username)
        # Déclencher l'événement input pour que Vue.js mette à jour v-model
        selenium.execute_script("""
            arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
        """, username_input)
        
        password_input.clear()
        password_input.send_keys(password)
        # Déclencher l'événement input pour que Vue.js mette à jour v-model
        selenium.execute_script("""
            arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
        """, password_input)
        
        # Attendre que Vue.js mette à jour les données
        WebDriverWait(selenium, 2).until(
            lambda driver: username_input.get_attribute('value') == username
        )
        
        # Obtenir l'URL actuelle avant la connexion
        url_before = selenium.current_url
        
        # Trouver l'instance Vue.js et appeler directement sa méthode login()
        # C'est plus fiable que de cliquer sur le bouton
        selenium.execute_script("""
            // Trouver l'instance Vue.js
            var vueInstance = null;
            // Chercher dans tous les éléments
            var allElements = document.querySelectorAll('*');
            for (var i = 0; i < allElements.length; i++) {
                if (allElements[i].__vue__) {
                    vueInstance = allElements[i].__vue__;
                    // Remonter jusqu'à l'instance racine si nécessaire
                    while (vueInstance.$parent) {
                        vueInstance = vueInstance.$parent;
                    }
                    break;
                }
            }
            // Si trouvé et que la méthode login existe, l'appeler
            if (vueInstance && typeof vueInstance.login === 'function') {
                vueInstance.login();
            } else {
                // Fallback: cliquer sur le bouton
                var button = document.querySelector('button[type="submit"]');
                if (button && !button.disabled) {
                    button.click();
                }
            }
        """)
        
        # Attendre que la requête AJAX soit terminée et la redirection JavaScript se fasse
        # La connexion réussit si on est redirigé (URL change) ou si un message de succès apparaît
        try:
            # Attendre soit la redirection, soit un message de succès
            WebDriverWait(selenium, timeout).until(
                lambda driver: (
                    driver.current_url != url_before or  # URL a changé (redirection)
                    driver.current_url == f"{live_server_url}/" or  # Redirigé vers l'accueil
                    "/customer" not in driver.current_url or  # Plus sur la page login
                    len([e for e in driver.find_elements(By.CSS_SELECTOR, '.alert-success') if e.is_displayed()]) > 0 or  # Message de succès visible
                    driver.execute_script("""
                        var el = document.querySelector('.alert-success');
                        return el !== null && el.offsetParent !== null;
                    """)
                )
            )
        except:
            # Si timeout, attendre encore un peu pour la redirection JavaScript
            # (Vue.js fait la redirection après la réponse AJAX qui peut prendre du temps)
            try:
                # Attendre que l'URL change vraiment
                WebDriverWait(selenium, 5).until(
                    lambda driver: driver.current_url != url_before
                )
            except:
                # Si toujours pas de changement d'URL, vérifier les messages
                try:
                    WebDriverWait(selenium, 3).until(
                        lambda driver: len([e for e in driver.find_elements(By.CSS_SELECTOR, '.alert-success, .alert-danger') if e.is_displayed()]) > 0
                    )
                except:
                    pass  # Continuer même si rien n'est détecté
        
        # Vérifier que la connexion a réussi
        current_url = selenium.current_url
        
        # Si on n'est plus sur /customer, la connexion a probablement réussi
        if "/customer" not in current_url or current_url == f"{live_server_url}/":
            return True
        
        # Vérifier s'il y a un message de succès
        try:
            success_message = selenium.find_element(By.CSS_SELECTOR, '.alert-success')
            if success_message.is_displayed():
                # Attendre la redirection après le message de succès
                WebDriverWait(selenium, 5).until(
                    lambda driver: driver.current_url != current_url or "/customer" not in driver.current_url
                )
                return True
        except:
            pass
        
        # Vérifier s'il y a un message d'erreur
        try:
            error_message = selenium.find_element(By.CSS_SELECTOR, '.alert-danger')
            if error_message.is_displayed():
                error_text = error_message.text.lower()
                if "incorrect" in error_text or "erreur" in error_text or "error" in error_text:
                    return False
        except:
            pass
        
        # Si on est toujours sur /customer après le timeout, vérifier l'état de la page
        page_source = selenium.page_source.lower()
        if "error" in page_source or "incorrect" in page_source or "incorrecte" in page_source:
            return False
        
        # Si aucun message d'erreur et qu'on est toujours sur /customer, considérer comme échec
        if "/customer" in current_url and current_url != f"{live_server_url}/":
            return False
        
        return True
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Erreur lors de la connexion: {e}")
        print(f"Détails complets:\n{error_details}")
        # Afficher l'état actuel de la page pour debug
        try:
            print(f"URL actuelle: {selenium.current_url}")
            print(f"Titre de la page: {selenium.title}")
            page_source_snippet = selenium.page_source[:500] if len(selenium.page_source) > 500 else selenium.page_source
            print(f"Extrait du code source: {page_source_snippet}")
        except:
            pass
        return False


def wait_for_page_load(selenium, timeout=10):
    """
    Attend que la page soit complètement chargée.
    
    Args:
        selenium: Instance WebDriver Selenium
        timeout: Timeout en secondes (défaut: 10)
    """
    WebDriverWait(selenium, timeout).until(
        lambda driver: driver.execute_script("return document.readyState") == "complete"
    )
    WebDriverWait(selenium, timeout).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )


def wait_for_element_clickable(selenium, locator, timeout=10):
    """
    Attend qu'un élément soit cliquable.
    
    Args:
        selenium: Instance WebDriver Selenium
        locator: Tuple (By, value) pour localiser l'élément
        timeout: Timeout en secondes (défaut: 10)
    
    Returns:
        WebElement: L'élément cliquable
    """
    return WebDriverWait(selenium, timeout).until(
        EC.element_to_be_clickable(locator)
    )


def safe_click(selenium, element):
    """
    Clique sur un élément de manière sécurisée (avec fallback JavaScript si nécessaire).
    
    Args:
        selenium: Instance WebDriver Selenium
        element: WebElement à cliquer
    """
    try:
        element.click()
    except:
        selenium.execute_script("arguments[0].click();", element)


def login_admin(selenium, live_server_url, username, password, timeout=10):
    """
    Connecte un utilisateur admin via Selenium de manière fiable et rapide.
    
    Args:
        selenium: Instance WebDriver Selenium
        live_server_url: URL du serveur Django live
        username: Nom d'utilisateur admin
        password: Mot de passe
        timeout: Timeout en secondes (défaut: 10)
    
    Returns:
        bool: True si la connexion réussit, False sinon
    """
    # Utiliser la même fonction login_user car le processus est identique
    return login_user(selenium, live_server_url, username, password, timeout)


def login_admin_django(selenium, live_server_url, username, password, timeout=15):
    """
    Connecte un utilisateur admin via l'interface admin Django (/admin/).
    Cette fonction se connecte directement sur /admin/ où se trouve le formulaire de connexion.
    
    Args:
        selenium: Instance WebDriver Selenium
        live_server_url: URL du serveur Django live
        username: Nom d'utilisateur admin
        password: Mot de passe
        timeout: Timeout en secondes (défaut: 15)
    
    Returns:
        bool: True si la connexion réussit et qu'on reste sur /admin/ (page principale), False sinon
    """
    try:
        # Aller sur /admin/ - Django redirige automatiquement vers /admin/login/ si non connecté
        selenium.get(f"{live_server_url}/admin/")
        
        # Attendre que la page se charge
        WebDriverWait(selenium, timeout).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Attendre que le formulaire de login soit présent
        username_input = WebDriverWait(selenium, timeout).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        password_input = WebDriverWait(selenium, timeout).until(
            EC.presence_of_element_located((By.NAME, "password"))
        )
        
        # Remplir le formulaire
        username_input.clear()
        username_input.send_keys(username)
        password_input.clear()
        password_input.send_keys(password)
        
        # Trouver et cliquer sur le bouton de soumission
        submit_button = WebDriverWait(selenium, timeout).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="submit"], button[type="submit"]'))
        )
        
        # Soumettre le formulaire
        submit_button.click()
        
        # Attendre que la redirection se fasse (on ne doit plus être sur /admin/login/)
        try:
            WebDriverWait(selenium, timeout).until(
                lambda driver: "/admin/login" not in driver.current_url
            )
        except TimeoutException:
            # Si on est toujours sur /admin/login/, vérifier s'il y a une erreur
            current_url = selenium.current_url
            if "/admin/login" in current_url:
                # Vérifier s'il y a un message d'erreur
                try:
                    error_elements = selenium.find_elements(By.CSS_SELECTOR, '.errorlist, .errornote, .alert-error')
                    if error_elements:
                        error_text = ' '.join([e.text for e in error_elements if e.is_displayed()])
                        if error_text:
                            print(f"Erreur de connexion: {error_text}")
                            return False
                except:
                    pass
                return False
        
        # Attendre que la page soit complètement chargée
        wait_for_page_load(selenium)
        
        # Vérifier qu'on est bien sur /admin/ et pas sur /admin/login/
        current_url = selenium.current_url
        if "/admin/login" in current_url:
            return False
        
        # Vérifier qu'il n'y a pas de formulaire de login (on est bien connecté)
        try:
            login_forms = selenium.find_elements(By.NAME, "username")
            if len(login_forms) > 0:
                # Vérifier si le formulaire est visible (peut être présent mais caché)
                visible_forms = [f for f in login_forms if f.is_displayed()]
                if len(visible_forms) > 0:
                    return False
        except:
            pass
        
        # Vérifier qu'on est sur /admin/ (page principale)
        if not current_url.rstrip('/').endswith('/admin'):
            # Essayer de naviguer vers /admin/ si on n'y est pas
            selenium.get(f"{live_server_url}/admin/")
            wait_for_page_load(selenium)
            current_url = selenium.current_url
            if "/admin/login" in current_url:
                return False
        
        return True
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Erreur lors de la connexion admin Django: {e}")
        print(f"Détails complets:\n{error_details}")
        try:
            print(f"URL actuelle: {selenium.current_url}")
            print(f"Titre de la page: {selenium.title}")
        except:
            pass
        return False


def create_chrome_driver(headless=False, options=None):
    """
    Crée une instance Chrome WebDriver de manière robuste.
    
    Args:
        headless: Si True, lance Chrome en mode headless (défaut: False)
        options: Options Chrome personnalisées (optionnel)
    
    Returns:
        webdriver.Chrome: Instance du driver Chrome
    
    Raises:
        WebDriverException: Si le driver ne peut pas être créé
    """
    from selenium import webdriver
    
    if options is None:
        options = Options()
    
    # Options de base pour la stabilité
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Mode headless si demandé
    if headless:
        options.add_argument('--headless=new')  # Nouveau mode headless de Chrome
    
    # Désactiver les logs verbeux
    options.add_argument('--log-level=3')
    options.add_argument('--silent')
    
    try:
        # Essayer de créer le driver avec les options par défaut
        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(10)
        return driver
    except WebDriverException as e:
        # Si échec, essayer avec le service explicite
        try:
            from selenium.webdriver.chrome.service import Service
            # Chercher chromedriver dans le PATH ou dans le répertoire courant
            service = Service()
            driver = webdriver.Chrome(service=service, options=options)
            driver.implicitly_wait(10)
            return driver
        except (WebDriverException, ImportError) as e2:
            # Dernière tentative : essayer sans service
            try:
                driver = webdriver.Chrome(options=options)
                driver.implicitly_wait(10)
                return driver
            except Exception as e3:
                error_msg = (
                    f"Impossible de créer le driver Chrome. "
                    f"Erreurs: {e}, {e2}, {e3}. "
                    f"Assurez-vous que Chrome et chromedriver sont installés et dans le PATH."
                )
                raise WebDriverException(error_msg) from e3

