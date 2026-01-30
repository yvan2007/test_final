"""
Tests unitaires pour les modèles Contact
Tests boîte blanche : couverture instructions, branches
"""
import pytest
from contact.models import Contact, NewsLetter


@pytest.mark.unit
@pytest.mark.django_db
class TestContact:
    """Tests pour le modèle Contact"""
    
    def test_contact_creation(self):
        """Test création Contact"""
        contact = Contact.objects.create(
            nom='John Doe',
            email='john@example.com',
            sujet='Test Subject',
            message='Test message',
            status=True
        )
        assert contact.nom == 'John Doe'
        assert contact.email == 'john@example.com'
        assert contact.sujet == 'Test Subject'
        assert contact.message == 'Test message'
        assert contact.status is True
    
    def test_contact_str(self):
        """Test méthode __str__"""
        contact = Contact.objects.create(
            nom='Test User',
            email='test@example.com',
            sujet='Subject',
            message='Message',
            status=True
        )
        assert str(contact) == 'Test User'


@pytest.mark.unit
@pytest.mark.django_db
class TestNewsLetter:
    """Tests pour le modèle NewsLetter"""
    
    def test_newsletter_creation(self):
        """Test création NewsLetter"""
        newsletter = NewsLetter.objects.create(
            email='test@example.com',
            status=True
        )
        assert newsletter.email == 'test@example.com'
        assert newsletter.status is True
    
    def test_newsletter_str(self):
        """Test méthode __str__"""
        newsletter = NewsLetter.objects.create(
            email='test@example.com',
            status=True
        )
        assert str(newsletter) == 'test@example.com'


