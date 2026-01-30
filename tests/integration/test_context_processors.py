"""
Tests d'intégration pour les context processors
Tests boîte noire
"""
import pytest
from website.context_processors import categories, site_infos, cities, galeries, horaires, cart
from shop.models import CategorieEtablissement
from website.models import SiteInfo, Galerie, Horaire


@pytest.mark.integration
@pytest.mark.django_db
class TestContextProcessors:
    """Tests d'intégration pour les context processors"""
    
    def test_categories_processor(self, client, categorie_etablissement):
        """Test context processor categories"""
        request = client.get('/').wsgi_request
        context = categories(request)
        assert 'cat' in context
        assert categorie_etablissement in context['cat']
    
    def test_site_infos_processor(self, client, site_info):
        """Test context processor site_infos"""
        request = client.get('/').wsgi_request
        context = site_infos(request)
        assert 'infos' in context
        assert context['infos'] == site_info
    
    def test_cities_processor(self, client, city):
        """Test context processor cities"""
        request = client.get('/').wsgi_request
        context = cities(request)
        assert 'cities' in context
        assert city in context['cities']
    
    def test_cart_processor_authenticated(self, authenticated_client, panier, user):
        """Test context processor cart avec utilisateur authentifié"""
        request = authenticated_client.get('/').wsgi_request
        context = cart(request)
        assert 'cart' in context


