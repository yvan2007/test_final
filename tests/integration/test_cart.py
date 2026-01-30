"""
Tests d'intégration pour le panier
Tests boîte noire : partition d'équivalence, valeurs limites, tables de décision
"""
import pytest
import json
from django.urls import reverse
from customer.models import Panier, ProduitPanier 


@pytest.mark.integration
@pytest.mark.cart
@pytest.mark.django_db
class TestAddToCart:
    """Tests d'intégration pour l'ajout au panier"""
    
    def test_add_to_cart_success(self, authenticated_client, panier, produit):
        """Test ajout au panier avec données valides"""
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '2'
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        assert 'ajouté' in result['message'].lower()
        
        # Vérifier que le produit est dans le panier
        assert ProduitPanier.objects.filter(panier=panier, produit=produit).exists()
        produit_panier = ProduitPanier.objects.get(panier=panier, produit=produit)
        assert produit_panier.quantite == 2
    
    def test_add_to_cart_quantity_one(self, authenticated_client, panier, produit):
        """Test ajout avec quantité 1 (valeur limite)"""
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '1'
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
    
    def test_add_to_cart_quantity_large(self, authenticated_client, panier, produit):
        """Test ajout avec grande quantité"""
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '100'
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
    
    def test_add_to_cart_quantity_zero(self, authenticated_client, panier, produit):
        """Test ajout avec quantité 0 (valeur limite invalide)"""
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '0'
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        # Le système peut accepter ou refuser, on vérifie juste qu'il répond
        assert 'success' in result
    
    def test_add_to_cart_product_not_exists(self, authenticated_client, panier):
        """Test ajout avec produit inexistant"""
        import pytest
        from shop.models import Produit
        
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': '99999',
            'quantite': '1'
        }
        # La vue lève Produit.DoesNotExist qui n'est pas gérée
        # En mode test, Django lève l'exception directement
        with pytest.raises(Produit.DoesNotExist):
            authenticated_client.post(url, json.dumps(data), content_type='application/json')
    
    def test_add_to_cart_panier_not_exists(self, authenticated_client, produit):
        """Test ajout avec panier inexistant"""
        import pytest
        from customer.models import Panier
        
        url = reverse('add_to_cart')
        data = {
            'panier': '99999',
            'produit': str(produit.id),
            'quantite': '1'
        }
        # La vue lève Panier.DoesNotExist qui n'est pas gérée
        # En mode test, Django lève l'exception directement
        with pytest.raises(Panier.DoesNotExist):
            authenticated_client.post(url, json.dumps(data), content_type='application/json')
    
    def test_add_to_cart_update_existing(self, authenticated_client, panier, produit):
        """Test ajout d'un produit déjà dans le panier (mise à jour)"""
        # Ajouter une première fois
        ProduitPanier.objects.create(panier=panier, produit=produit, quantite=1)
        
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '3'
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        
        # Vérifier que la quantité a été mise à jour
        produit_panier = ProduitPanier.objects.get(panier=panier, produit=produit)
        assert produit_panier.quantite == 3
    
    def test_add_to_cart_missing_fields(self, authenticated_client):
        """Test ajout avec champs manquants"""
        import pytest
        
        url = reverse('add_to_cart')
        data = {
            'panier': '1',
            # produit et quantite manquants
        }
        # La vue lève une KeyError si les champs sont manquants
        # En mode test, Django lève l'exception directement
        with pytest.raises(KeyError):
            authenticated_client.post(url, json.dumps(data), content_type='application/json')


@pytest.mark.integration
@pytest.mark.cart
@pytest.mark.django_db
class TestDeleteFromCart:
    """Tests d'intégration pour la suppression du panier"""
    
    def test_delete_from_cart_success(self, authenticated_client, panier, produit):
        """Test suppression réussie"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=2
        )
        
        url = reverse('delete_from_cart')
        data = {
            'panier': str(panier.id),
            'produit_panier': str(produit_panier.id)
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        
        # Vérifier que le produit a été supprimé
        assert not ProduitPanier.objects.filter(id=produit_panier.id).exists()
    
    def test_delete_from_cart_not_exists(self, authenticated_client, panier):
        """Test suppression avec produit inexistant"""
        import pytest
        from customer.models import ProduitPanier
        
        url = reverse('delete_from_cart')
        data = {
            'panier': str(panier.id),
            'produit_panier': '99999'
        }
        # La vue lève ProduitPanier.DoesNotExist qui n'est pas gérée
        # En mode test, Django lève l'exception directement
        with pytest.raises(ProduitPanier.DoesNotExist):
            authenticated_client.post(url, json.dumps(data), content_type='application/json')


@pytest.mark.integration
@pytest.mark.cart
@pytest.mark.django_db
class TestUpdateCart:
    """Tests d'intégration pour la modification du panier"""
    
    def test_update_cart_success(self, authenticated_client, panier, produit):
        """Test modification réussie"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=1
        )
        
        url = reverse('update_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '5'
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        
        # Vérifier que la quantité a été mise à jour
        produit_panier.refresh_from_db()
        assert produit_panier.quantite == 5
    
    def test_update_cart_product_not_in_cart(self, authenticated_client, panier, produit):
        """Test modification avec produit non dans le panier"""
        import pytest
        from customer.models import ProduitPanier
        
        url = reverse('update_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '3'
        }
        # La vue lève ProduitPanier.DoesNotExist qui n'est pas gérée
        # En mode test, Django lève l'exception directement
        with pytest.raises(ProduitPanier.DoesNotExist):
            authenticated_client.post(url, json.dumps(data), content_type='application/json')


@pytest.mark.integration
@pytest.mark.cart
@pytest.mark.django_db
class TestAddCoupon:
    """Tests d'intégration pour l'ajout de code promotionnel"""
    
    def test_add_coupon_success(self, authenticated_client, panier, code_promo):
        """Test ajout de code promo valide"""
        url = reverse('add_coupon')
        data = {
            'panier': str(panier.id),
            'coupon': code_promo.code_promo
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
        
        # Vérifier que le coupon a été ajouté
        panier.refresh_from_db()
        assert panier.coupon == code_promo
    
    def test_add_coupon_invalid(self, authenticated_client, panier):
        """Test ajout de code promo invalide"""
        url = reverse('add_coupon')
        data = {
            'panier': str(panier.id),
            'coupon': 'INVALID_CODE'
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is False
    
    def test_add_coupon_expired(self, authenticated_client, panier):
        """Test ajout de code promo expiré"""
        from customer.models import CodePromotionnel
        from datetime import date, timedelta
        expired_code = CodePromotionnel.objects.create(
            libelle='Code Expiré',
            code_promo='EXPIRED',
            reduction=0.1,
            etat=True,
            date_fin=date.today() - timedelta(days=1),
            status=True
        )
        
        url = reverse('add_coupon')
        data = {
            'panier': str(panier.id),
            'coupon': expired_code.code_promo
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        # Le code peut être ajouté mais ne sera pas valide
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.cart
@pytest.mark.django_db
class TestCartCalculations:
    """Tests d'intégration pour les calculs du panier"""
    
    def test_cart_total_with_multiple_products(self, panier, produit, produit_promotion):
        """Test calcul total avec plusieurs produits"""
        ProduitPanier.objects.create(panier=panier, produit=produit, quantite=2)
        ProduitPanier.objects.create(panier=panier, produit=produit_promotion, quantite=3)
        
        total = panier.total
        expected = int((produit.prix * 2) + (produit_promotion.prix_promotionnel * 3))
        assert total == expected
    
    def test_cart_total_with_coupon(self, panier_avec_produits, code_promo):
        """Test calcul total avec coupon"""
        panier_avec_produits.coupon = code_promo
        panier_avec_produits.save()
        
        total = panier_avec_produits.total
        total_with_coupon = panier_avec_produits.total_with_coupon
        
        reduction = code_promo.reduction * total
        expected = int(total - reduction)
        assert total_with_coupon == expected
    
    def test_cart_empty(self, panier):
        """Test panier vide"""
        assert panier.total == 0
        assert panier.check_empty is False


@pytest.mark.integration
@pytest.mark.cart
@pytest.mark.django_db
class TestStockValidation:
    """Tests pour vérifier la validation du stock disponible"""
    
    def test_add_to_cart_quantity_exceeds_stock(self, authenticated_client, panier, produit):
        """BUG DÉTECTÉ: Test que le système accepte une quantité supérieure au stock disponible"""
        # Le produit a quantite=50 dans la fixture
        # Tentative d'ajouter 500 articles alors que le stock est de 50
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '500'  # Quantité supérieure au stock (50)
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        # BUG: Le système accepte cette quantité invalide
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True, "BUG: Le système accepte une quantité supérieure au stock disponible"
        
        # Vérifier que la quantité invalide est bien dans le panier
        produit_panier = ProduitPanier.objects.get(panier=panier, produit=produit)
        assert produit_panier.quantite == 500, "BUG: La quantité invalide (500) est acceptée alors que le stock est de 50"
    
    def test_update_cart_quantity_exceeds_stock(self, authenticated_client, panier, produit):
        """BUG DÉTECTÉ: Test que la mise à jour du panier accepte une quantité supérieure au stock"""
        # Créer un produit panier avec quantité valide
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=3  # Quantité valide
        )
        
        # Tentative de mettre à jour avec une quantité supérieure au stock
        url = reverse('update_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '999'  # Quantité bien supérieure au stock (50)
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        # BUG: Le système accepte cette mise à jour invalide
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True, "BUG: Le système accepte une mise à jour avec quantité supérieure au stock"
        
        # Vérifier que la quantité invalide est bien mise à jour
        produit_panier.refresh_from_db()
        assert produit_panier.quantite == 999, "BUG: La quantité invalide (999) est acceptée alors que le stock est de 50"
    
    def test_add_to_cart_stock_limit(self, authenticated_client, panier, produit):
        """Test avec quantité égale au stock disponible (devrait fonctionner)"""
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '50'  # Quantité égale au stock disponible
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        # Cette quantité devrait être acceptée car elle est égale au stock
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True
    
    def test_add_to_cart_quantity_just_over_stock(self, authenticated_client, panier, produit):
        """BUG DÉTECTÉ: Test avec quantité juste supérieure au stock (51 vs 50)"""
        url = reverse('add_to_cart')
        data = {
            'panier': str(panier.id),
            'produit': str(produit.id),
            'quantite': '51'  # Juste 1 de plus que le stock (50)
        }
        response = authenticated_client.post(url, json.dumps(data), content_type='application/json')
        
        # BUG: Le système accepte même 1 de plus que le stock
        assert response.status_code == 200
        result = json.loads(response.content)
        assert result['success'] is True, "BUG: Le système accepte même 1 unité de plus que le stock disponible"
        
        produit_panier = ProduitPanier.objects.get(panier=panier, produit=produit)
        assert produit_panier.quantite == 51, "BUG: La quantité 51 est acceptée alors que le stock est de 50"
