"""
Tests de performance avec Locust
Charge et stress tests
"""
from locust import HttpUser, task, between
import random


class EcommerceUser(HttpUser):
    """Utilisateur simulé pour les tests de charge"""
    wait_time = between(1, 3)  # Attendre entre 1 et 3 secondes entre les tâches
    
    def on_start(self):
        """Actions à effectuer au démarrage de chaque utilisateur"""
        # Optionnel : se connecter
        pass
    
    @task(3)
    def view_homepage(self):
        """Voir la page d'accueil (poids 3)"""
        self.client.get("/")
    
    @task(2)
    def view_shop(self):
        """Voir la page shop (poids 2)"""
        self.client.get("/deals/")
    
    @task(1)
    def view_product(self):
        """Voir un produit (poids 1)"""
        # Utiliser un slug de produit existant si possible
        self.client.get("/deals/produit/test-product")
    
    @task(1)
    def view_cart(self):
        """Voir le panier (poids 1)"""
        self.client.get("/deals/cart")
    
    @task(1)
    def view_contact(self):
        """Voir la page contact (poids 1)"""
        self.client.get("/contact/")


class AdminUser(HttpUser):
    """Utilisateur admin simulé"""
    wait_time = between(2, 5)
    
    def on_start(self):
        """Connexion admin"""
        # Se connecter en tant qu'admin
        self.client.post("/customer/post", json={
            "username": "admin_demo",
            "password": "AdminDemo123!"
        })
    
    @task(2)
    def view_dashboard(self):
        """Voir le dashboard (poids 2)"""
        self.client.get("/deals/dashboard/")
    
    @task(1)
    def view_articles(self):
        """Voir les articles (poids 1)"""
        self.client.get("/deals/article-detail/")
    
    @task(1)
    def view_orders(self):
        """Voir les commandes (poids 1)"""
        self.client.get("/deals/commande-reçu/")


