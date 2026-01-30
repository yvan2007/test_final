"""
Tests unitaires pour toutes les propriétés (@property)
Tests boîte blanche : couverture de toutes les branches
"""
import pytest
from customer.models import Panier, ProduitPanier
from shop.models import Produit
from customer.models import PasswordResetToken
from django.utils.timezone import now
from datetime import timedelta, date


@pytest.mark.unit
@pytest.mark.django_db
class TestPanierProperties:
    """Tests pour les propriétés du modèle Panier"""
    
    def test_total_calcul_simple(self, panier, produit):
        """Test calcul total avec un produit"""
        ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=2
        )
        expected = int(produit.prix * 2)
        assert panier.total == expected
    
    def test_total_calcul_multiple_products(self, panier, produit, produit_promotion):
        """Test calcul total avec plusieurs produits"""
        ProduitPanier.objects.create(panier=panier, produit=produit, quantite=2)
        ProduitPanier.objects.create(panier=panier, produit=produit_promotion, quantite=3)
        
        expected = int((produit.prix * 2) + (produit_promotion.prix_promotionnel * 3))
        assert panier.total == expected
    
    def test_total_with_coupon_10_percent(self, panier_avec_produits, code_promo):
        """Test total_with_coupon avec réduction de 10%"""
        panier_avec_produits.coupon = code_promo
        panier_avec_produits.save()
        
        total = panier_avec_produits.total
        total_with_coupon = panier_avec_produits.total_with_coupon
        
        reduction = code_promo.reduction * total
        expected = int(total - reduction)
        assert total_with_coupon == expected
    
    def test_total_with_coupon_50_percent(self, panier_avec_produits):
        """Test total_with_coupon avec réduction de 50%"""
        from customer.models import CodePromotionnel
        code = CodePromotionnel.objects.create(
            libelle='Code 50%',
            code_promo='CODE50',
            reduction=0.5,
            etat=True,
            date_fin=date.today() + timedelta(days=30),
            status=True
        )
        panier_avec_produits.coupon = code
        panier_avec_produits.save()
        
        total = panier_avec_produits.total
        total_with_coupon = panier_avec_produits.total_with_coupon
        
        expected = int(total * 0.5)
        assert total_with_coupon == expected
    
    def test_total_without_coupon(self, panier_avec_produits):
        """Test total_with_coupon sans coupon"""
        total = panier_avec_produits.total
        total_with_coupon = panier_avec_produits.total_with_coupon
        assert total_with_coupon == total
    
    def test_check_empty_true(self, panier_avec_produits):
        """Test check_empty avec produits"""
        assert panier_avec_produits.check_empty is True
    
    def test_check_empty_false(self, panier):
        """Test check_empty sans produits"""
        assert panier.check_empty is False


@pytest.mark.unit
@pytest.mark.django_db
class TestProduitPanierProperties:
    """Tests pour les propriétés du modèle ProduitPanier"""
    
    def test_total_normal_product(self, panier, produit):
        """Test total avec produit normal"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=5
        )
        expected = produit.prix * 5
        assert produit_panier.total == expected
    
    def test_total_promotion_product(self, panier, produit_promotion):
        """Test total avec produit en promotion"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit_promotion,
            quantite=3
        )
        expected = produit_promotion.prix_promotionnel * 3
        assert produit_panier.total == expected
    
    def test_total_quantity_one(self, panier, produit):
        """Test total avec quantité 1"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=1
        )
        assert produit_panier.total == produit.prix
    
    def test_total_quantity_zero(self, panier, produit):
        """Test total avec quantité 0 (cas limite)"""
        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=0
        )
        assert produit_panier.total == 0


@pytest.mark.unit
@pytest.mark.django_db
class TestProduitProperties:
    """Tests pour les propriétés du modèle Produit"""
    
    def test_check_promotion_active(self, produit_promotion):
        """Test check_promotion avec promotion active"""
        assert produit_promotion.check_promotion is True
    
    def test_check_promotion_no_dates(self, produit):
        """Test check_promotion sans dates"""
        assert produit.check_promotion is False
    
    def test_check_promotion_future_start(self, etablissement, categorie_produit, image_file):
        """Test check_promotion avec date début future"""
        future_start = date.today() + timedelta(days=5)
        produit = Produit.objects.create(
            nom='Future Promo',
            description='Desc',
            description_deal='Deal',
            prix=10000.0,
            prix_promotionnel=9000.0,
            date_debut_promo=future_start,
            date_fin_promo=future_start + timedelta(days=10),
            categorie=categorie_produit,
            etablissement=etablissement,
            image=image_file,
            status=True
        )
        assert produit.check_promotion is False
    
    def test_check_promotion_expired_end(self, etablissement, categorie_produit, image_file):
        """Test check_promotion avec date fin expirée"""
        past_end = date.today() - timedelta(days=1)
        produit = Produit.objects.create(
            nom='Expired Promo',
            description='Desc',
            description_deal='Deal',
            prix=10000.0,
            prix_promotionnel=9000.0,
            date_debut_promo=past_end - timedelta(days=10),
            date_fin_promo=past_end,
            categorie=categorie_produit,
            etablissement=etablissement,
            image=image_file,
            status=True
        )
        assert produit.check_promotion is False
    
    def test_check_promotion_today_start(self, etablissement, categorie_produit, image_file):
        """Test check_promotion avec date début aujourd'hui"""
        today = date.today()
        produit = Produit.objects.create(
            nom='Today Start',
            description='Desc',
            description_deal='Deal',
            prix=10000.0,
            prix_promotionnel=9000.0,
            date_debut_promo=today,
            date_fin_promo=today + timedelta(days=7),
            categorie=categorie_produit,
            etablissement=etablissement,
            image=image_file,
            status=True
        )
        assert produit.check_promotion is True
    
    def test_check_promotion_today_end(self, etablissement, categorie_produit, image_file):
        """Test check_promotion avec date fin aujourd'hui"""
        today = date.today()
        produit = Produit.objects.create(
            nom='Today End',
            description='Desc',
            description_deal='Deal',
            prix=10000.0,
            prix_promotionnel=9000.0,
            date_debut_promo=today - timedelta(days=7),
            date_fin_promo=today,
            categorie=categorie_produit,
            etablissement=etablissement,
            image=image_file,
            status=True
        )
        assert produit.check_promotion is True


@pytest.mark.unit
@pytest.mark.django_db
class TestPasswordResetTokenProperties:
    """Tests pour les propriétés du modèle PasswordResetToken"""
    
    def test_is_valid_fresh_token(self, user):
        """Test is_valid avec token frais (< 1h)"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='fresh_token'
        )
        assert token.is_valid() is True
    
    def test_is_valid_expired_token(self, user):
        """Test is_valid avec token expiré (> 1h)"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='expired_token'
        )
        token.created_at = now() - timedelta(hours=2)
        token.save()
        assert token.is_valid() is False
    
    def test_is_valid_exactly_one_hour(self, user):
        """Test is_valid avec token exactement 1h (cas limite)"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='one_hour_token'
        )
        token.created_at = now() - timedelta(hours=1, minutes=-1)  # Juste sous 1h
        token.save()
        assert token.is_valid() is True
    
    def test_is_valid_just_expired(self, user):
        """Test is_valid avec token juste expiré (cas limite)"""
        token = PasswordResetToken.objects.create(
            user=user,
            token='just_expired'
        )
        token.created_at = now() - timedelta(hours=1, minutes=1)  # Juste au-dessus de 1h
        token.save()
        assert token.is_valid() is False


