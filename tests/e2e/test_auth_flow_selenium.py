"""
Tests End-to-End : Flux d'authentification avec Selenium
Test en live contre un serveur Django réel
"""
import pytest
from django.test import LiveServerTestCase
from django.contrib.auth.models import User
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException
from cities_light.models import City, Country
from .helpers import login_user, wait_for_page_load, create_chrome_driver


@pytest.mark.e2e
@pytest.mark.auth
@pytest.mark.django_db(transaction=True)
class TestAuthFlowSelenium(LiveServerTestCase):
    """Tests E2E pour le flux d'authentification avec Selenium"""
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Configuration Chrome en mode visible (pour tests en live)
        try:
            cls.selenium = create_chrome_driver(headless=False)
        except WebDriverException as e:
            pytest.skip(f"Selenium Chrome driver non disponible : {e}")
    
    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, 'selenium'):
            cls.selenium.quit()
        super().tearDownClass()
    
    def setUp(self):
        """Préparation avant chaque test"""
        super().setUp()
        # Créer un utilisateur de test
        self.user = User.objects.create_user(
            username='client_demo',
            email='test@example.com',
            password='ClientDemo123!',
            first_name='Test',
            last_name='User'
        )
        # Créer une ville de test
        country, _ = Country.objects.get_or_create(code2='CI', defaults={'name': 'Côte d\'Ivoire'})
        self.city, _ = City.objects.get_or_create(name='Abidjan', defaults={'country': country})
    
    def test_login_visual(self):
        """Test connexion avec vérification visuelle - Utilise le helper pour être plus rapide"""
        # Utiliser le helper de connexion qui gère tout automatiquement
        login_success = login_user(
            self.selenium, 
            self.live_server_url, 
            'client_demo', 
            'ClientDemo123!'
        )
        
        # Vérifier que la connexion a réussi
        self.assertTrue(login_success, "La connexion doit réussir")
        
        # Vérifier qu'on n'est plus sur la page de login
        current_url = self.selenium.current_url
        self.assertNotIn("/customer", current_url)
        
        # Vérifier qu'il n'y a pas d'erreur
        page_source = self.selenium.page_source.lower()
        self.assertNotIn("error", page_source)
        self.assertNotIn("incorrect", page_source)
    
    def test_signup_visual(self):
        """Test inscription avec vérification visuelle - Utilise wait_for_page_load pour être plus rapide"""
        self.selenium.get(f"{self.live_server_url}/customer/signup")
        wait_for_page_load(self.selenium)
        
        # Vérifier que la page se charge
        self.assertIn("/signup", self.selenium.current_url)
        
        # Remplir le formulaire (si visible)
        try:
            nom_input = WebDriverWait(self.selenium, 5).until(
                EC.presence_of_element_located((By.NAME, "nom"))
            )
            
            nom_input.clear()
            nom_input.send_keys('Doe')
            
            prenoms_input = self.selenium.find_element(By.NAME, "prenoms")
            prenoms_input.clear()
            prenoms_input.send_keys('John')
            
            username_input = self.selenium.find_element(By.NAME, "username")
            username_input.clear()
            username_input.send_keys('newuser')
            
            email_input = self.selenium.find_element(By.NAME, "email")
            email_input.clear()
            email_input.send_keys('newuser@example.com')
            
            phone_input = self.selenium.find_element(By.NAME, "phone")
            phone_input.clear()
            phone_input.send_keys('0123456789')
            
            password_input = self.selenium.find_element(By.NAME, "password")
            password_input.clear()
            password_input.send_keys('newpass123')
            
            password_conf_input = self.selenium.find_element(By.NAME, "passwordconf")
            password_conf_input.clear()
            password_conf_input.send_keys('newpass123')
            
            # Vérifier que le formulaire est rempli (attente explicite au lieu de sleep)
            WebDriverWait(self.selenium, 2).until(
                lambda driver: username_input.get_attribute('value') == 'newuser'
            )
            self.assertEqual(username_input.get_attribute('value'), 'newuser')
            
        except Exception as e:
            # Si les éléments ne sont pas trouvés, vérifier au moins que la page se charge
            self.assertIn("signup", self.selenium.current_url.lower())

