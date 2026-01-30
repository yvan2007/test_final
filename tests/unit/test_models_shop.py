"""
Tests unitaires pour les modèles Shop
Tests boîte blanche : couverture instructions, branches, conditions
"""
import pytest
from datetime import date, timedelta
from shop.models import Produit, Etablissement, CategorieProduit, CategorieEtablissement, Favorite


@pytest.mark.unit
@pytest.mark.django_db
class TestProduit:
    """Tests pour le modèle Produit"""
    
    def test_produit_creation(self, produit):
        """Test création produit"""
        assert produit.nom == 'Produit Test'
        assert produit.prix == 10000.0
        assert produit.prix_promotionnel == 9000.0
        assert produit.quantite == 50
        assert produit.status is True
    
    def test_produit_slug_auto_generated(self, produit):
        """Test génération automatique du slug"""
        assert produit.slug is not None
        assert len(produit.slug) > 0
    
    def test_produit_check_promotion_active(self, produit_promotion):
        """Test check_promotion avec promotion active"""
        assert produit_promotion.check_promotion is True
    
    def test_produit_check_promotion_inactive_no_dates(self, produit):
        """Test check_promotion sans dates de promotion"""
        assert produit.check_promotion is False
    
    def test_produit_check_promotion_future_start(self, etablissement, categorie_produit, image_file):
        """Test check_promotion avec date début future"""
        future_date = date.today() + timedelta(days=7)
        produit = Produit.objects.create(
            nom='Produit Future',
            description='Description',
            description_deal='Deal',
            prix=10000.0,
            prix_promotionnel=9000.0,
            date_debut_promo=future_date,
            date_fin_promo=future_date + timedelta(days=7),
            categorie=categorie_produit,
            etablissement=etablissement,
            image=image_file,
            status=True
        )
        assert produit.check_promotion is False
    
    def test_produit_check_promotion_expired(self, etablissement, categorie_produit, image_file):
        """Test check_promotion avec date fin passée"""
        past_date = date.today() - timedelta(days=7)
        produit = Produit.objects.create(
            nom='Produit Expired',
            description='Description',
            description_deal='Deal',
            prix=10000.0,
            prix_promotionnel=9000.0,
            date_debut_promo=past_date - timedelta(days=7),
            date_fin_promo=past_date,
            categorie=categorie_produit,
            etablissement=etablissement,
            image=image_file,
            status=True
        )
        assert produit.check_promotion is False
    
    def test_produit_super_deal(self, produit_super_deal):
        """Test produit super deal"""
        assert produit_super_deal.super_deal is True
    
    def test_produit_str(self, produit):
        """Test méthode __str__"""
        assert str(produit) == produit.nom
    
    def test_produit_categorie_etab_auto_set(self, produit, etablissement):
        """Test que categorie_etab est automatiquement défini"""
        assert produit.categorie_etab == etablissement.categorie


@pytest.mark.unit
@pytest.mark.django_db
class TestEtablissement:
    """Tests pour le modèle Etablissement"""
    
    def test_etablissement_creation(self, etablissement):
        """Test création établissement"""
        assert etablissement.nom == 'Test Restaurant'
        assert etablissement.user is not None
        assert etablissement.categorie is not None
        assert etablissement.status is True
    
    def test_etablissement_slug_auto_generated(self, etablissement):
        """Test génération automatique du slug"""
        assert etablissement.slug is not None
        assert len(etablissement.slug) > 0
    
    def test_etablissement_user_auto_update(self, admin_user, categorie_etablissement, city, image_file):
        """Test mise à jour automatique du user"""
        etablissement = Etablissement.objects.create(
            user=admin_user,
            nom='New Restaurant',
            description='Description',
            categorie=categorie_etablissement,
            ville=city,
            adresse='123 Test',
            pays='CI',
            contact_1='0123456789',
            email='new@example.com',
            nom_du_responsable='Doe',
            prenoms_duresponsable='John',
            logo=image_file,
            couverture=image_file
        )
        admin_user.refresh_from_db()
        assert admin_user.last_name == 'Doe'
        assert admin_user.first_name == 'John'
        assert admin_user.email == 'new@example.com'
    
    def test_etablissement_str(self, etablissement):
        """Test méthode __str__"""
        assert str(etablissement) == etablissement.nom


@pytest.mark.unit
@pytest.mark.django_db
class TestFavorite:
    """Tests pour le modèle Favorite"""
    
    def test_favorite_creation(self, user, produit):
        """Test création favori"""
        favorite = Favorite.objects.create(
            user=user,
            produit=produit
        )
        assert favorite.user == user
        assert favorite.produit == produit
    
    def test_favorite_unique_together(self, user, produit):
        """Test contrainte unique (user, produit)"""
        Favorite.objects.create(user=user, produit=produit)
        # Tentative de créer un doublon doit échouer
        with pytest.raises(Exception):
            Favorite.objects.create(user=user, produit=produit)
    
    def test_favorite_str(self, user, produit):
        """Test méthode __str__"""
        favorite = Favorite.objects.create(user=user, produit=produit)
        expected = f"{user.username} - {produit.nom}"
        assert str(favorite) == expected


@pytest.mark.unit
@pytest.mark.django_db
class TestCategorieProduit:
    """Tests pour le modèle CategorieProduit"""
    
    def test_categorie_produit_creation(self, categorie_produit):
        """Test création catégorie produit"""
        assert categorie_produit.nom == 'Plat'
        assert categorie_produit.status is True
    
    def test_categorie_produit_slug_auto_generated(self, categorie_produit):
        """Test génération automatique du slug"""
        assert categorie_produit.slug is not None
        assert len(categorie_produit.slug) > 0
    
    def test_categorie_produit_str(self, categorie_produit):
        """Test méthode __str__"""
        assert str(categorie_produit) == categorie_produit.nom


@pytest.mark.unit
@pytest.mark.django_db
class TestCategorieEtablissement:
    """Tests pour le modèle CategorieEtablissement"""
    
    def test_categorie_etablissement_creation(self, categorie_etablissement):
        """Test création catégorie établissement"""
        assert categorie_etablissement.nom == 'Restaurant'
        assert categorie_etablissement.status is True
    
    def test_categorie_etablissement_slug_auto_generated(self, categorie_etablissement):
        """Test génération automatique du slug"""
        assert categorie_etablissement.slug is not None
        assert len(categorie_etablissement.slug) > 0
    
    def test_categorie_etablissement_str(self, categorie_etablissement):
        """Test méthode __str__"""
        assert str(categorie_etablissement) == categorie_etablissement.nom


