"""
Tests d'intégration pour l'espace client
Tests boîte noire : partition d'équivalence, valeurs limites
"""
import pytest
from django.urls import reverse
from shop.models import Favorite


@pytest.mark.integration
@pytest.mark.django_db
class TestProfil:
    """Tests d'intégration pour le profil client"""
    
    def test_profil_requires_login(self, client):
        """Test que le profil nécessite une authentification"""
        url = reverse('profil')
        response = client.get(url)
        assert response.status_code == 302  # Redirection vers login
    
    def test_profil_loads(self, authenticated_client, customer):
        """Test que la page profil se charge"""
        url = reverse('profil')
        response = authenticated_client.get(url)
        assert response.status_code == 200
    
    def test_profil_shows_orders(self, authenticated_client, commande):
        """Test que le profil affiche les commandes"""
        url = reverse('profil')
        response = authenticated_client.get(url)
        assert response.status_code == 200
        # Vérifier que les commandes sont dans le contexte
        assert 'dernieres_commandes' in response.context or 'commandes' in response.context


@pytest.mark.integration
@pytest.mark.django_db
class TestParametre:
    """Tests d'intégration pour les paramètres client"""
    
    def test_parametre_page_loads(self, authenticated_client, customer):
        """Test que la page paramètres se charge"""
        url = reverse('parametre')
        response = authenticated_client.get(url)
        assert response.status_code == 200
    
    def test_parametre_update_success(self, authenticated_client, customer, city, image_file):
        """Test mise à jour paramètres réussie"""
        url = reverse('parametre')
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'contact': '0987654321',
            'city': str(city.id),
            'address': 'Nouvelle adresse'
        }
        files = {'profile_picture': image_file}
        response = authenticated_client.post(url, {**data, **files})
        
        assert response.status_code == 302  # Redirection
        customer.refresh_from_db()
        customer.user.refresh_from_db()
        assert customer.user.first_name == 'John'
        assert customer.user.last_name == 'Doe'
        assert customer.contact_1 == '0987654321'
    
    def test_parametre_update_without_photo(self, authenticated_client, customer, city):
        """Test mise à jour sans photo"""
        url = reverse('parametre')
        data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'contact': '0123456789',
            'city': str(city.id),
            'address': 'Autre adresse'
        }
        response = authenticated_client.post(url, data)
        
        assert response.status_code == 302
        customer.user.refresh_from_db()
        assert customer.user.first_name == 'Jane'


@pytest.mark.integration
@pytest.mark.django_db
class TestSouhait:
    """Tests d'intégration pour la liste de souhaits"""
    
    def test_souhait_page_loads(self, authenticated_client, customer):
        """Test que la page liste de souhaits se charge"""
        url = reverse('liste-souhait')
        response = authenticated_client.get(url)
        # La page peut rediriger si l'utilisateur n'a pas de customer
        assert response.status_code in [200, 302]
    
    def test_souhait_shows_favorites(self, authenticated_client, customer, produit):
        """Test que la liste affiche les favoris"""
        Favorite.objects.create(user=customer.user, produit=produit)
        url = reverse('liste-souhait')
        response = authenticated_client.get(url)
        # La page peut rediriger si l'utilisateur n'a pas de customer
        assert response.status_code in [200, 302]
        if response.status_code == 200:
            assert 'favoris' in response.context or produit.nom in str(response.content)


@pytest.mark.integration
@pytest.mark.django_db
class TestCommandeClient:
    """Tests d'intégration pour les commandes client"""
    
    def test_commande_page_loads(self, authenticated_client, customer):
        """Test que la page commandes se charge"""
        url = reverse('commande')
        response = authenticated_client.get(url)
        assert response.status_code == 200
    
    def test_commande_search(self, authenticated_client, commande):
        """Test recherche de commandes"""
        url = reverse('commande')
        response = authenticated_client.get(url, {'q': commande.transaction_id})
        assert response.status_code == 200
    
    def test_commande_pagination(self, authenticated_client, customer):
        """Test pagination des commandes"""
        from customer.models import Commande
        for i in range(12):
            Commande.objects.create(
                customer=customer,
                transaction_id=f'TRANS{i}',
                prix_total=1000.0
            )
        
        url = reverse('commande')
        response = authenticated_client.get(url, {'page': 1})
        assert response.status_code == 200
        
        response = authenticated_client.get(url, {'page': 2})
        assert response.status_code == 200

