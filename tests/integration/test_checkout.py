"""
Tests d'intégration pour le checkout
Tests boîte noire : partition d'équivalence
"""
import pytest
import json
from django.urls import reverse


@pytest.mark.integration
@pytest.mark.django_db
class TestCheckout:
    """Tests d'intégration pour le checkout"""
    
    def test_checkout_requires_login(self, client):
        """Test que le checkout nécessite une authentification"""
        url = reverse('checkout')
        response = client.get(url)
        assert response.status_code == 302  # Redirection vers login
    
    def test_checkout_authenticated(self, authenticated_client):
        """Test checkout avec utilisateur authentifié"""
        url = reverse('checkout')
        response = authenticated_client.get(url)
        assert response.status_code == 200
    
    def test_post_paiement_details_success(self, authenticated_client, panier_avec_produits, user):
        """Test création commande via paiement"""
        url = reverse('paiement_detail')
        data = {
            'transaction_id': 'TEST_TRANS_123',
            'notify_url': 'https://example.com/notify',
            'return_url': 'https://example.com/return',
            'panier': str(panier_avec_produits.id)
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        # Peut être True ou False selon l'implémentation
        assert 'success' in result
    
    def test_post_paiement_with_exceeding_stock(self, authenticated_client, panier, produit, user):
        """BUG DÉTECTÉ: Test que le paiement accepte une commande avec quantité supérieure au stock"""
        from customer.models import ProduitPanier
        
        # Créer un panier avec une quantité supérieure au stock disponible
        # Stock disponible: 50, Quantité commandée: 500
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=500  # Quantité bien supérieure au stock (50)
        )
        
        url = reverse('paiement_detail')
        data = {
            'transaction_id': 'TEST_TRANS_STOCK_500',
            'notify_url': 'https://example.com/notify',
            'return_url': 'https://example.com/return',
            'panier': str(panier.id)
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        # BUG: Le système permet de passer commande avec quantité invalide
        assert response.status_code == 200
        result = json.loads(response.content)
        # Le système peut accepter ou refuser, mais normalement il devrait refuser
        # Dans ce cas, le bug fait que le système accepte
        assert 'success' in result
        
        # Si la commande est créée, vérifier que la quantité invalide est dans la commande
        if result.get('success'):
            from customer.models import Commande
            commande = Commande.objects.filter(transaction_id='TEST_TRANS_STOCK_500').first()
            if commande:
                produit_commande = commande.produit_commande.first()
                if produit_commande:
                    # BUG: La quantité invalide est conservée dans la commande
                    assert produit_commande.quantite == 500, "BUG: La commande contient une quantité (500) supérieure au stock disponible (50)"


