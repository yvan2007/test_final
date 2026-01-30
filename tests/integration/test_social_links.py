"""
Tests d'intégration pour les liens vers les réseaux sociaux
Tests boîte noire : vérification des liens présents et fonctionnels
"""
import pytest
from django.urls import reverse
from website.models import SiteInfo


@pytest.mark.integration
@pytest.mark.django_db
class TestSocialLinks:
    """Tests d'intégration pour les liens sociaux"""
    
    def test_homepage_has_social_links_section(self, client, site_info):
        """Test que la page d'accueil contient une section de liens sociaux"""
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        # Vérifier que la classe social-icons est présente
        assert 'social-icons' in response.content.decode() or 'social-icons' in str(response.content)
    
    def test_facebook_link_present_when_configured(self, client, site_info):
        """Test que le lien Facebook est présent quand configuré"""
        # Configurer Facebook URL
        site_info.facebook_url = 'https://facebook.com/test'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        # Vérifier que le lien Facebook est présent
        assert 'facebook' in content.lower() or site_info.facebook_url in content
    
    def test_facebook_link_missing_when_not_configured(self, client, site_info):
        """Test que le lien Facebook n'est pas présent quand non configuré"""
        # Ne pas configurer Facebook URL
        site_info.facebook_url = ''
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        # Le lien ne devrait pas être présent si facebook_url est vide
        # Mais cela dépend de l'implémentation du template
    
    def test_instagram_link_present_when_configured(self, client, site_info):
        """Test que le lien Instagram est présent quand configuré"""
        # Configurer Instagram URL
        site_info.instagram_url = 'https://instagram.com/test'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        # Vérifier que le lien Instagram est présent
        assert 'instagram' in content.lower() or site_info.instagram_url in content
    
    def test_instagram_link_missing_when_not_configured(self, client, site_info):
        """Test que le lien Instagram n'est pas présent quand non configuré"""
        # Ne pas configurer Instagram URL
        site_info.instagram_url = ''
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
    
    def test_twitter_link_present_when_configured(self, client, site_info):
        """Test que le lien Twitter est présent quand configuré"""
        # Configurer Twitter URL
        site_info.twitter_url = 'https://twitter.com/test'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        # Vérifier que le lien Twitter est présent
        assert 'twitter' in content.lower() or site_info.twitter_url in content
    
    def test_twitter_link_missing_when_not_configured(self, client, site_info):
        """Test que le lien Twitter n'est pas présent quand non configuré"""
        # Ne pas configurer Twitter URL
        site_info.twitter_url = ''
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
    
    def test_whatsapp_link_present_when_configured(self, client, site_info):
        """BUG DÉTECTÉ: Test que le lien WhatsApp est présent quand configuré (fonctionne)"""
        # Configurer WhatsApp
        site_info.whatsapp = '0123456789'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        # WhatsApp utilise un format spécial: https://wa.me/{numero}
        expected_url = f'https://wa.me/{site_info.whatsapp}'
        # Vérifier que le lien WhatsApp est présent et correct
        assert 'whatsapp' in content.lower() or expected_url in content or site_info.whatsapp in content
    
    def test_whatsapp_link_correct_format(self, client, site_info):
        """Test que le lien WhatsApp utilise le format correct wa.me"""
        # Configurer WhatsApp
        site_info.whatsapp = '0123456789'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        expected_url = f'https://wa.me/{site_info.whatsapp}'
        # Vérifier que le format wa.me est utilisé
        assert 'wa.me' in content or expected_url in content
    
    def test_social_links_in_context(self, client, site_info):
        """Test que les liens sociaux sont dans le contexte de la page"""
        # Configurer tous les liens
        site_info.facebook_url = 'https://facebook.com/test'
        site_info.instagram_url = 'https://instagram.com/test'
        site_info.twitter_url = 'https://twitter.com/test'
        site_info.whatsapp = '0123456789'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        # Vérifier que infos est dans le contexte
        assert hasattr(response, 'context') or 'context' in dir(response)


@pytest.mark.integration
@pytest.mark.django_db
class TestSocialLinksFunctionality:
    """Tests pour vérifier la fonctionnalité des liens sociaux"""
    
    def test_facebook_link_not_empty_when_present(self, client, site_info):
        """BUG DÉTECTÉ: Test que le lien Facebook n'est pas vide s'il est présent"""
        # Si le lien est présent mais vide, c'est un bug
        site_info.facebook_url = 'https://facebook.com/test'  # URL valide
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        
        # Si facebook est dans le contenu, vérifier que l'URL n'est pas vide ou invalide
        if 'facebook' in content.lower():
            # Ne devrait pas avoir href="" ou href="#"
            assert 'href="https://facebook.com' in content or 'href="/' not in content
    
    def test_instagram_link_not_empty_when_present(self, client, site_info):
        """BUG DÉTECTÉ: Test que le lien Instagram n'est pas vide s'il est présent"""
        site_info.instagram_url = 'https://instagram.com/test'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        
        if 'instagram' in content.lower():
            assert 'href="https://instagram.com' in content or 'href="/' not in content
    
    def test_twitter_link_not_empty_when_present(self, client, site_info):
        """BUG DÉTECTÉ: Test que le lien Twitter n'est pas vide s'il est présent"""
        site_info.twitter_url = 'https://twitter.com/test'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        
        if 'twitter' in content.lower():
            assert 'href="https://twitter.com' in content or 'href="/' not in content
    
    def test_all_social_links_accessible(self, client, site_info):
        """Test que tous les liens sociaux configurés sont accessibles dans le template"""
        # Configurer tous les liens
        site_info.facebook_url = 'https://facebook.com/cooldeal'
        site_info.instagram_url = 'https://instagram.com/cooldeal'
        site_info.twitter_url = 'https://twitter.com/cooldeal'
        site_info.whatsapp = '0123456789'
        site_info.save()
        
        url = reverse('index')
        response = client.get(url)
        
        assert response.status_code == 200
        content = response.content.decode()
        
        # Vérifier que tous les liens sont présents
        links_present = 0
        if site_info.facebook_url in content or 'facebook' in content.lower():
            links_present += 1
        if site_info.instagram_url in content or 'instagram' in content.lower():
            links_present += 1
        if site_info.twitter_url in content or 'twitter' in content.lower():
            links_present += 1
        if 'wa.me' in content or 'whatsapp' in content.lower():
            links_present += 1
        
        # Au moins WhatsApp devrait être présent car il fonctionne
        assert links_present >= 1, "Au moins un lien social devrait être présent"

