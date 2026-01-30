"""
Tests d'intégration pour les produits
Tests boîte noire : partition d'équivalence, valeurs limites
"""
import pytest
from django.urls import reverse
from shop.models import Favorite


@pytest.mark.integration
@pytest.mark.products
@pytest.mark.django_db
class TestShop:
    """Tests d'intégration pour la page shop"""
    
    def test_shop_page_loads(self, client):
        """Test que la page shop se charge"""
        url = reverse('shop')
        response = client.get(url)
        assert response.status_code == 200
    
    def test_shop_shows_active_products(self, client, produit, produit_promotion):
        """Test que seuls les produits actifs sont affichés"""
        url = reverse('shop')
        response = client.get(url)
        assert response.status_code == 200
        assert produit.nom in str(response.content) or produit.slug in str(response.content)


@pytest.mark.integration
@pytest.mark.products
@pytest.mark.django_db
class TestProductDetail:
    """Tests d'intégration pour le détail produit"""
    
    def test_product_detail_exists(self, client, produit):
        """Test détail produit existant"""
        url = reverse('product_detail', args=[produit.slug])
        response = client.get(url)
        assert response.status_code == 200
    
    def test_product_detail_not_exists(self, client):
        """Test détail produit inexistant"""
        url = reverse('product_detail', args=['nonexistent-slug'])
        response = client.get(url)
        assert response.status_code == 404
    
    def test_product_detail_shows_promotion(self, client, produit_promotion):
        """Test affichage prix promotionnel"""
        url = reverse('product_detail', args=[produit_promotion.slug])
        response = client.get(url)
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.products
@pytest.mark.django_db
class TestToggleFavorite:
    """Tests d'intégration pour les favoris"""
    
    def test_add_favorite(self, authenticated_client, produit):
        """Test ajout favori"""
        url = reverse('toggle_favorite', args=[produit.id])
        response = authenticated_client.post(url)
        
        assert response.status_code == 302  # Redirection
        assert Favorite.objects.filter(user=authenticated_client.session['_auth_user_id'], produit=produit).exists()
    
    def test_remove_favorite(self, authenticated_client, user, produit):
        """Test retrait favori"""
        Favorite.objects.create(user=user, produit=produit)
        url = reverse('toggle_favorite', args=[produit.id])
        response = authenticated_client.post(url)
        
        assert response.status_code == 302
        assert not Favorite.objects.filter(user=user, produit=produit).exists()
    
    def test_favorite_not_authenticated(self, client, produit):
        """Test favori sans authentification"""
        url = reverse('toggle_favorite', args=[produit.id])
        response = client.post(url)
        # Redirection vers login
        assert response.status_code in [302, 401, 403]


