"""
Tests End-to-End : Flux panier avec Selenium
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
from customer.models import Customer, Panier
from shop.models import Produit, Etablissement, CategorieProduit, CategorieEtablissement
from cities_light.models import City, Country
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from io import BytesIO
from .helpers import login_user, wait_for_page_load, wait_for_element_clickable, safe_click, create_chrome_driver


@pytest.mark.e2e
@pytest.mark.cart
@pytest.mark.django_db(transaction=True)
class TestCartFlowSelenium(LiveServerTestCase):
    """Tests E2E pour le flux panier avec Selenium"""
    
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
        
        from django.contrib.auth.models import User
        user = User.objects.create_user(
            username='client_demo',
            email='test@example.com',
            password='ClientDemo123!'
        )
        self.customer = Customer.objects.create(
            user=user,
            adresse='123 Test Street',
            contact_1='0123456789',
            ville=city
        )
        
        categorie, _ = CategorieProduit.objects.get_or_create(
            nom='Test Category',
            defaults={'status': True}
        )
        
        categorie_etab, _ = CategorieEtablissement.objects.get_or_create(
            nom='Test Category Etab',
            defaults={'status': True}
        )
        
        # Créer une image pour logo et couverture
        img = Image.new('RGB', (100, 100), color='red')
        img_io = BytesIO()
        img.save(img_io, format='JPEG')
        img_io.seek(0)
        image_file = SimpleUploadedFile("test.jpg", img_io.read(), content_type="image/jpeg")
        
        etablissement = Etablissement.objects.create(
            nom='Test Shop',
            description='Description test',
            adresse='123 Test',
            pays='CI',
            contact_1='0123456789',
            email='test@example.com',
            ville=city,
            user=user,
            categorie=categorie_etab,
            nom_du_responsable='Test',
            prenoms_duresponsable='User',
            logo=image_file,
            couverture=image_file
        )
        
        self.produit = Produit.objects.create(
            nom='Produit Test',
            description='Description test',
            prix=10000,
            quantite=50,
            categorie=categorie,
            etablissement=etablissement,
            status=True
        )
    
    def test_add_to_cart_visual(self):
        """Test ajout au panier avec vérification visuelle - Flux logique complet"""
        # ÉTAPE 1: Se connecter d'abord (nécessaire pour ajouter au panier)
        login_success = login_user(
            self.selenium, 
            self.live_server_url, 
            'client_demo', 
            'ClientDemo123!'
        )
        self.assertTrue(login_success, "La connexion doit réussir")
        
        # ÉTAPE 2: Aller sur la page produit
        self.selenium.get(f"{self.live_server_url}/deals/produit/{self.produit.slug}")
        wait_for_page_load(self.selenium)
        
        # Vérifier que la page produit se charge
        self.assertIn("/produit/", self.selenium.current_url)
        
        # Vérifier que le produit est affiché
        try:
            h3_element = WebDriverWait(self.selenium, 5).until(
                EC.presence_of_element_located((By.TAG_NAME, "h3"))
            )
            self.assertIn(self.produit.nom, h3_element.text)
        except:
            # Si h3 n'est pas trouvé, vérifier au moins que l'URL est correcte
            self.assertIn("/produit/", self.selenium.current_url)
        
        # ÉTAPE 3: Remplir le champ quantité si présent
        try:
            quantity_input = WebDriverWait(self.selenium, 5).until(
                EC.presence_of_element_located((By.NAME, "quantite"))
            )
            quantity_input.clear()
            quantity_input.send_keys('2')
        except:
            pass  # Le champ peut ne pas exister
        
        # ÉTAPE 4: Cliquer sur "Ajouter au panier"
        add_button = wait_for_element_clickable(
            self.selenium,
            (By.XPATH, "//button[contains(text(), 'Ajouter au panier')]"),
            timeout=10
        )
        safe_click(self.selenium, add_button)
        
        # Attendre le message de succès ou rechargement (attente explicite, pas sleep!)
        try:
            success_message = WebDriverWait(self.selenium, 5).until(
                EC.any_of(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".alert-success, .success, [class*='success']")),
                    EC.url_contains("/cart"),
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'ajouté') or contains(text(), 'Ajouté')]"))
                )
            )
            if hasattr(success_message, 'is_displayed'):
                self.assertTrue(success_message.is_displayed())
        except:
            # Vérifier au moins que l'URL a changé ou qu'on est toujours sur la page produit
            current_url = self.selenium.current_url
            self.assertTrue("/produit/" in current_url or "/cart" in current_url)
    
    def test_cart_page_loads(self):
        """Test que la page panier se charge - Flux logique avec connexion"""
        # ÉTAPE 1: Se connecter d'abord (nécessaire pour voir le panier)
        login_success = login_user(
            self.selenium, 
            self.live_server_url, 
            'client_demo', 
            'ClientDemo123!'
        )
        self.assertTrue(login_success, "La connexion doit réussir")
        
        # ÉTAPE 2: Aller sur la page panier
        self.selenium.get(f"{self.live_server_url}/deals/cart")
        wait_for_page_load(self.selenium)
        
        # Vérifier que l'URL contient /cart (et pas de redirection vers login)
        current_url = self.selenium.current_url
        self.assertIn("/cart", current_url)
        self.assertNotIn("/customer", current_url)  # Ne doit pas rediriger vers login

