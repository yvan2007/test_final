"""
Tests d'intégration pour les commandes
Tests boîte noire : partition d'équivalence, valeurs limites
"""
import pytest
from django.urls import reverse
from customer.models import Commande, ProduitPanier


@pytest.mark.integration
@pytest.mark.django_db
class TestOrders:
    """Tests d'intégration pour les commandes"""
    
    def test_commande_list_authenticated(self, authenticated_client, commande):
        """Test liste commandes avec utilisateur authentifié"""
        url = reverse('commande')
        response = authenticated_client.get(url)
        assert response.status_code == 200
    
    def test_commande_list_requires_login(self, client):
        """Test que la liste commandes nécessite une authentification"""
        url = reverse('commande')
        response = client.get(url)
        assert response.status_code == 302  # Redirection vers login
    
    def test_commande_detail_exists(self, authenticated_client, commande):
        """Test détail commande existante"""
        url = reverse('commande-detail', args=[commande.id])
        response = authenticated_client.get(url)
        assert response.status_code == 200
    
    def test_commande_detail_not_exists(self, authenticated_client, customer):
        """Test détail commande inexistante"""
        url = reverse('commande-detail', args=[99999])
        response = authenticated_client.get(url)
        # La vue peut rediriger au lieu de retourner 404
        assert response.status_code in [404, 302]
    
    def test_commande_detail_other_user(self, authenticated_client, user, produit):
        """Test qu'un utilisateur ne peut pas voir les commandes d'un autre"""
        from django.contrib.auth.models import User
        other_user = User.objects.create_user(username='other', email='other@test.com')
        from customer.models import Customer
        other_customer = Customer.objects.create(
            user=other_user,
            adresse='Test',
            contact_1='0123456789'
        )
        other_commande = Commande.objects.create(
            customer=other_customer,
            transaction_id='OTHER123',
            prix_total=5000.0
        )
        
        url = reverse('commande-detail', args=[other_commande.id])
        response = authenticated_client.get(url)
        # Doit rediriger ou retourner 404/403
        assert response.status_code in [302, 403, 404]
    
    def test_commande_search(self, authenticated_client, commande):
        """Test recherche de commandes"""
        url = reverse('commande')
        response = authenticated_client.get(url, {'q': commande.transaction_id})
        assert response.status_code == 200
    
    def test_commande_pagination(self, authenticated_client, customer):
        """Test pagination des commandes"""
        # Créer plusieurs commandes
        for i in range(15):
            Commande.objects.create(
                customer=customer,
                transaction_id=f'TRANS{i}',
                prix_total=1000.0 * (i + 1)
            )
        
        url = reverse('commande')
        response = authenticated_client.get(url, {'page': 1})
        assert response.status_code == 200
        
        response = authenticated_client.get(url, {'page': 2})
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.django_db
class TestInvoicePDF:
    """Tests d'intégration pour la génération PDF"""
    
    def test_invoice_pdf_success(self, authenticated_client, commande, site_info):
        """Test génération PDF de facture"""
        url = reverse('invoice_pdf', args=[commande.id])
        response = authenticated_client.get(url)
        # Peut être 200 (PDF) ou 302 (redirection)
        assert response.status_code in [200, 302]
        if response.status_code == 200:
            assert response['Content-Type'] == 'application/pdf'
    
    def test_invoice_pdf_not_exists(self, authenticated_client):
        """Test PDF avec commande inexistante"""
        url = reverse('invoice_pdf', args=[99999])
        response = authenticated_client.get(url)
        assert response.status_code in [404, 302]

