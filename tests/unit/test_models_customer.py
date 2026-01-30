"""
Tests unitaires pour les modèles Customer
Tests boîte blanche : couverture instructions, branches, conditions
"""
import pytest
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.utils.timezone import now
from datetime import timedelta, date
from customer.models import Customer, Panier, Commande, ProduitPanier, CodePromotionnel, PasswordResetToken


@pytest.mark.unit
@pytest.mark.django_db
class TestCustomer:
    """Tests pour le modèle Customer"""
    
    def test_customer_creation(self, user, city):
        """Test création customer avec user"""
        customer = Customer.objects.create(
            user=user,
            adresse='123 Test Street',
            contact_1='0123456789',
            ville=city
        )
        assert customer.user == user
        assert customer.adresse == '123 Test Street'
        assert customer.contact_1 == '0123456789'
        assert customer.ville == city
        assert customer.status is True
    
    def test_customer_str(self, customer):
        """Test méthode __str__"""
        assert str(customer) == customer.user.username
    
    def test_customer_with_photo(self, user, city, image_file):
        """Test customer avec photo"""
        customer = Customer.objects.create(
            user=user,
            adresse='123 Test',
            contact_1='0123456789',
            ville=city,
            photo=image_file
        )
        assert customer.photo is not None
        assert customer.photo.name.startswith('clients/photo')


@pytest.mark.unit
@pytest.mark.django_db
class TestPanier:
    """Tests pour le modèle Panier"""
    
    def test_panier_creation_with_customer(self, customer, session):
        """Test création panier avec customer"""
        panier = Panier.objects.create(
            customer=customer,
            session_id=session
        )
        assert panier.customer == customer
        assert panier.session_id == session
        assert panier.status is True
    
    def test_panier_creation_session_only(self, session):
        """Test création panier avec session uniquement"""
        panier = Panier.objects.create(session_id=session)
        assert panier.customer is None
        assert panier.session_id == session
    
    def test_panier_total_empty(self, panier):
        """Test propriété total avec panier vide"""
        assert panier.total == 0
    
    def test_panier_total_with_products(self, panier_avec_produits):
        """Test propriété total avec produits"""
        total = panier_avec_produits.total
        assert total > 0
        assert isinstance(total, int)
    
    def test_panier_total_with_coupon(self, panier_avec_produits, code_promo):
        """Test propriété total_with_coupon"""
        panier_avec_produits.coupon = code_promo
        panier_avec_produits.save()
        
        total = panier_avec_produits.total
        total_with_coupon = panier_avec_produits.total_with_coupon
        
        reduction = code_promo.reduction * total
        expected = int(total - reduction)
        assert total_with_coupon == expected
    
    def test_panier_total_without_coupon(self, panier_avec_produits):
        """Test total_with_coupon sans coupon"""
        total = panier_avec_produits.total
        total_with_coupon = panier_avec_produits.total_with_coupon
        assert total_with_coupon == total
    
    def test_panier_check_empty_true(self, panier_avec_produits):
        """Test check_empty avec panier contenant des produits"""
        assert panier_avec_produits.check_empty is True
    
    def test_panier_check_empty_false(self, panier):
        """Test check_empty avec panier vide"""
        assert panier.check_empty is False
    
    def test_panier_str(self, panier):
        """Test méthode __str__"""
        assert str(panier) == "panier"


@pytest.mark.unit
@pytest.mark.django_db
class TestCommande:
    """Tests pour le modèle Commande"""
    
    def test_commande_creation(self, customer):
        """Test création commande"""
        commande = Commande.objects.create(
            customer=customer,
            transaction_id='TEST123',
            prix_total=10000.0,
            status=True
        )
        assert commande.customer == customer
        assert commande.transaction_id == 'TEST123'
        assert commande.prix_total == 10000.0
        assert commande.status is True
    
    def test_commande_check_paiement(self, commande):
        """Test propriété check_paiement"""
        # La propriété retourne toujours True actuellement
        assert commande.check_paiement is True
    
    def test_commande_str(self, commande):
        """Test méthode __str__"""
        assert str(commande) == "commande"


@pytest.mark.unit
@pytest.mark.django_db
class TestProduitPanier:
    """Tests pour le modèle ProduitPanier"""
    
    def test_produit_panier_creation(self, panier, produit):
        """Test création ProduitPanier"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=3
        )
        assert produit_panier.panier == panier
        assert produit_panier.produit == produit
        assert produit_panier.quantite == 3
    
    def test_produit_panier_total_normal(self, panier, produit):
        """Test propriété total avec produit normal"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=2
        )
        expected = produit.prix * 2
        assert produit_panier.total == expected
    
    def test_produit_panier_total_promotion(self, panier, produit_promotion):
        """Test propriété total avec produit en promotion"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit_promotion,
            quantite=2
        )
        expected = produit_promotion.prix_promotionnel * 2
        assert produit_panier.total == expected


@pytest.mark.unit
@pytest.mark.django_db
class TestPasswordResetToken:
    """Tests pour le modèle PasswordResetToken"""
    
    def test_token_creation(self, user):
        """Test création token"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='test_token_123'
        )
        assert token.user == user
        assert token.token == 'test_token_123'
    
    def test_token_is_valid_fresh(self, user):
        """Test is_valid avec token frais"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='test_token_123'
        )
        assert token.is_valid() is True
    
    def test_token_is_valid_expired(self, user):
        """Test is_valid avec token expiré"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='test_token_123'
        )
        # Simuler expiration en modifiant created_at
        token.created_at = now() - timedelta(hours=2)
        token.save()
        assert token.is_valid() is False
    
    def test_token_str(self, user):
        """Test méthode __str__"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='test_token_123'
        )
        assert str(token) == f"Token for {user.username}"


@pytest.mark.unit
@pytest.mark.django_db
class TestCodePromotionnel:
    """Tests pour le modèle CodePromotionnel"""
    
    def test_code_promo_creation(self):
        """Test création code promotionnel"""
        code = CodePromotionnel.objects.create(
            libelle='Code Test',
            code_promo='TEST10',
            reduction=0.1,
            etat=True,
            date_fin=date.today() + timedelta(days=30),
            status=True
        )
        assert code.libelle == 'Code Test'
        assert code.code_promo == 'TEST10'
        assert code.reduction == 0.1
        assert code.etat is True
    
    def test_code_promo_str(self, code_promo):
        """Test méthode __str__"""
        assert str(code_promo) == code_promo.libelle


