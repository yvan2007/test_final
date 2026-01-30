"""
Tests d'intégration pour l'authentification
Tests boîte noire : partition d'équivalence, valeurs limites
"""
import pytest
import json
from django.contrib.auth.models import User
from django.urls import reverse
from customer.models import Customer


@pytest.mark.integration
@pytest.mark.auth
@pytest.mark.django_db
class TestLogin:
    """Tests d'intégration pour le login"""
    
    def test_login_with_username_success(self, client, user):
        """Test login avec username valide"""
        url = reverse('post')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        assert 'connectés' in result['message'].lower()
    
    def test_login_with_email_success(self, client, user):
        """Test login avec email valide"""
        url = reverse('post')
        data = {
            'username': 'test@example.com',
            'password': 'testpass123'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
    
    def test_login_wrong_password(self, client, user):
        """Test login avec mot de passe incorrect"""
        url = reverse('post')
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_login_user_not_exists(self, client):
        """Test login avec utilisateur inexistant"""
        url = reverse('post')
        data = {
            'username': 'nonexistent',
            'password': 'password'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_login_empty_username(self, client):
        """Test login avec username vide (valeur limite)"""
        url = reverse('post')
        data = {
            'username': '',
            'password': 'password'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_login_empty_password(self, client, user):
        """Test login avec password vide (valeur limite)"""
        url = reverse('post')
        data = {
            'username': 'testuser',
            'password': ''
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_login_inactive_user(self, client):
        """Test login avec utilisateur inactif"""
        user = User.objects.create_user(
            username='inactive',
            email='inactive@test.com',
            password='pass123',
            is_active=False
        )
        url = reverse('post')
        data = {
            'username': 'inactive',
            'password': 'pass123'
        }
        response = client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False


@pytest.mark.integration
@pytest.mark.auth
@pytest.mark.django_db
class TestSignup:
    """Tests d'intégration pour l'inscription"""
    
    def test_signup_page_loads(self, client):
        """Test que la page signup se charge"""
        url = reverse('guests_signup')
        response = client.get(url)
        assert response.status_code == 200
    
    def test_signup_authenticated_redirect(self, authenticated_client):
        """Test redirection si déjà authentifié"""
        url = reverse('guests_signup')
        response = authenticated_client.get(url)
        assert response.status_code == 302  # Redirection


@pytest.mark.integration
@pytest.mark.auth
@pytest.mark.django_db
class TestInscription:
    """Tests d'intégration pour l'inscription (POST)"""
    
    def test_inscription_success(self, client, city, image_file):
        """Test inscription avec données valides"""
        url = reverse('inscription')
        data = {
            'nom': 'Doe',
            'prenoms': 'John',
            'username': 'newuser',
            'email': 'newuser@example.com',
            'phone': '0123456789',
            'ville': str(city.id),
            'adresse': '123 Test Street',
            'password': 'newpass123',
            'passwordconf': 'newpass123'
        }
        files = {'file': image_file}
        response = client.post(url, {**data, **files})
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        
        # Vérifier que l'utilisateur a été créé
        assert User.objects.filter(username='newuser').exists()
        user = User.objects.get(username='newuser')
        assert Customer.objects.filter(user=user).exists()
    
    def test_inscription_password_mismatch(self, client, city):
        """Test inscription avec mots de passe différents"""
        url = reverse('inscription')
        data = {
            'nom': 'Doe',
            'prenoms': 'John',
            'username': 'user2',
            'email': 'user2@example.com',
            'phone': '0123456789',
            'ville': str(city.id),
            'adresse': '123 Test',
            'password': 'pass123',
            'passwordconf': 'pass456'
        }
        response = client.post(url, data)
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_inscription_invalid_email(self, client, city):
        """Test inscription avec email invalide"""
        url = reverse('inscription')
        data = {
            'nom': 'Doe',
            'prenoms': 'John',
            'username': 'user3',
            'email': 'invalid-email',
            'phone': '0123456789',
            'ville': str(city.id),
            'adresse': '123 Test',
            'password': 'pass123',
            'passwordconf': 'pass123'
        }
        response = client.post(url, data)
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_inscription_username_exists(self, client, user, city):
        """Test inscription avec username existant"""
        url = reverse('inscription')
        data = {
            'nom': 'Doe',
            'prenoms': 'John',
            'username': 'testuser',  # Déjà existant
            'email': 'different@example.com',
            'phone': '0123456789',
            'ville': str(city.id),
            'adresse': '123 Test',
            'password': 'pass123',
            'passwordconf': 'pass123'
        }
        response = client.post(url, data)
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_inscription_email_exists(self, client, user, city):
        """Test inscription avec email existant"""
        url = reverse('inscription')
        data = {
            'nom': 'Doe',
            'prenoms': 'John',
            'username': 'differentuser',
            'email': 'test@example.com',  # Déjà existant
            'phone': '0123456789',
            'ville': str(city.id),
            'adresse': '123 Test',
            'password': 'pass123',
            'passwordconf': 'pass123'
        }
        response = client.post(url, data)
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_inscription_missing_fields(self, client):
        """Test inscription avec champs manquants"""
        url = reverse('inscription')
        data = {
            'nom': 'Doe',
            # Champs manquants
        }
        response = client.post(url, data)
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False


@pytest.mark.integration
@pytest.mark.auth
@pytest.mark.django_db
class TestPasswordReset:
    """Tests d'intégration pour la réinitialisation de mot de passe"""
    
    def test_request_reset_password_success(self, client, user):
        """Test demande de réinitialisation avec email valide"""
        from customer.models import PasswordResetToken
        url = reverse('request_reset_password')
        data = {'email': 'test@example.com'}
        response = client.post(url, data)
        
        # Vérifier qu'un token a été créé
        assert PasswordResetToken.objects.filter(user=user).exists()
    
    def test_request_reset_password_invalid_email(self, client):
        """Test demande avec email invalide"""
        url = reverse('request_reset_password')
        data = {'email': 'invalid-email'}
        response = client.post(url, data)
        
        assert response.status_code == 302  # Redirection
    
    def test_request_reset_password_email_not_exists(self, client):
        """Test demande avec email inexistant"""
        url = reverse('request_reset_password')
        data = {'email': 'nonexistent@example.com'}
        response = client.post(url, data)
        
        assert response.status_code == 302


@pytest.mark.integration
@pytest.mark.auth
@pytest.mark.django_db
class TestDeconnexion:
    """Tests d'intégration pour la déconnexion"""
    
    def test_deconnexion_success(self, authenticated_client):
        """Test déconnexion réussie"""
        url = reverse('deconnexion')
        response = authenticated_client.get(url)
        
        assert response.status_code == 302  # Redirection vers login
        assert response.url == reverse('login')


