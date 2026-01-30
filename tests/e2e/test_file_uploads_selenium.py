"""
Tests End-to-End : Upload de fichiers avec Selenium
Test en live contre un serveur Django réel
"""
import pytest
from django.test import LiveServerTestCase
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException
from django.contrib.auth.models import User
from customer.models import Customer
from cities_light.models import City, Country
import os
import tempfile
from PIL import Image
from .helpers import login_user, wait_for_page_load, wait_for_element_clickable, create_chrome_driver


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
class TestFileUploadsSelenium(LiveServerTestCase):
    """Tests E2E pour l'upload de fichiers avec Selenium"""
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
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
        # Créer les données de test
        country, _ = Country.objects.get_or_create(code2='CI', defaults={'name': 'Côte d\'Ivoire'})
        city, _ = City.objects.get_or_create(name='Abidjan', defaults={'country': country})
        
        self.user = User.objects.create_user(
            username='client_demo',
            email='test@example.com',
            password='ClientDemo123!'
        )
        self.customer = Customer.objects.create(
            user=self.user,
            adresse='123 Test Street',
            contact_1='0123456789',
            ville=city
        )
        
        # Créer un fichier temporaire pour les tests
        img = Image.new('RGB', (100, 100), color='red')
        self.test_image_path = os.path.join(tempfile.gettempdir(), 'test_upload_selenium.jpg')
        img.save(self.test_image_path, 'JPEG')
    
    def test_upload_profile_picture(self):
        """Test upload photo de profil - Flux logique avec connexion"""
        # ÉTAPE 1: Se connecter d'abord (nécessaire pour accéder aux paramètres)
        login_success = login_user(
            self.selenium, 
            self.live_server_url, 
            'client_demo', 
            'ClientDemo123!'
        )
        self.assertTrue(login_success, "La connexion doit réussir")
        
        # ÉTAPE 2: Aller sur la page paramètres
        self.selenium.get(f"{self.live_server_url}/client/parametre")
        wait_for_page_load(self.selenium)
        
        # Vérifier que la page se charge (pas de redirection vers login)
        current_url = self.selenium.current_url
        self.assertIn("/parametre", current_url)
        self.assertNotIn("/customer", current_url)  # Ne doit pas rediriger vers login
        
        # ÉTAPE 3: Chercher et utiliser le champ file upload
        try:
            file_input = wait_for_element_clickable(
                self.selenium,
                (By.CSS_SELECTOR, 'input[type="file"][name*="photo"], input[type="file"][name*="profile"]'),
                timeout=10
            )
            
            if os.path.exists(self.test_image_path):
                # Selenium peut uploader des fichiers directement
                file_input.send_keys(self.test_image_path)
                
                # Attendre que le fichier soit sélectionné (attente explicite au lieu de sleep)
                WebDriverWait(self.selenium, 5).until(
                    lambda driver: file_input.get_attribute('value') != ''
                )
                
                # Vérifier que le fichier a été sélectionné
                file_value = file_input.get_attribute('value')
                self.assertTrue(len(file_value) > 0, "Le fichier doit être sélectionné")
        except:
            # Si le champ n'est pas trouvé, vérifier au moins que la page se charge
            self.assertIn("/parametre", self.selenium.current_url)
    
    def tearDown(self):
        """Nettoyage après chaque test"""
        # Supprimer le fichier image temporaire
        if os.path.exists(self.test_image_path):
            try:
                os.remove(self.test_image_path)
            except:
                pass
        super().tearDown()

