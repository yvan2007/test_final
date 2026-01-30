"""
Tests d'intégration pour le contact
Tests boîte noire : partition d'équivalence, valeurs limites
"""
import pytest
import json
from django.urls import reverse
from contact.models import Contact, NewsLetter


@pytest.mark.integration
@pytest.mark.django_db
class TestContact:
    """Tests d'intégration pour le contact"""
    
    def test_contact_page_loads(self, client):
        """Test que la page contact se charge"""
        url = reverse('contact')
        response = client.get(url)
        assert response.status_code == 200
    
    def test_post_contact_success(self, client):
        """Test envoi message contact valide"""
        url = reverse('post_contact')
        data = {
            'nom': 'John Doe',
            'email': 'john@example.com',
            'sujet': 'Test Subject',
            'messages': 'Test message content'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        
        # Vérifier que le message a été créé
        assert Contact.objects.filter(email='john@example.com').exists()
    
    def test_post_contact_invalid_email(self, client):
        """Test contact avec email invalide"""
        url = reverse('post_contact')
        data = {
            'nom': 'John Doe',
            'email': 'invalid-email',
            'sujet': 'Test',
            'messages': 'Message'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_post_contact_missing_fields(self, client):
        """Test contact avec champs manquants"""
        import pytest
        
        url = reverse('post_contact')
        data = {
            'nom': 'John Doe',
            # Champs manquants (email, sujet, messages)
        }
        # La vue actuelle lève une KeyError si les champs sont manquants
        # En mode test, Django lève l'exception directement
        with pytest.raises(KeyError):
            client.post(url, json.dumps(data), content_type='application/json')


@pytest.mark.integration
@pytest.mark.django_db
class TestNewsletter:
    """Tests d'intégration pour la newsletter"""
    
    def test_post_newsletter_success(self, client):
        """Test inscription newsletter valide"""
        url = reverse('post_newsletter')
        data = {
            'email': 'newsletter@example.com'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
    
    def test_post_newsletter_invalid_email(self, client):
        """Test newsletter avec email invalide"""
        url = reverse('post_newsletter')
        data = {
            'email': 'invalid-email'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False


