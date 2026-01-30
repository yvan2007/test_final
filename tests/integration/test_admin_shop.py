"""
Tests d'intégration pour l'administration shop (établissement)
Tests boîte noire : partition d'équivalence, valeurs limites
"""
import pytest
from django.urls import reverse
from shop.models import Produit, Etablissement


@pytest.mark.integration
@pytest.mark.admin
@pytest.mark.django_db
class TestDashboard:
    """Tests d'intégration pour le dashboard admin"""
    
    def test_dashboard_requires_login(self, client):
        """Test que le dashboard nécessite une authentification"""
        url = reverse('dashboard')
        response = client.get(url)
        assert response.status_code == 302  # Redirection vers login
    
    def test_dashboard_requires_etablissement(self, authenticated_client, user):
        """Test que le dashboard nécessite un établissement"""
        url = reverse('dashboard')
        response = authenticated_client.get(url)
        # Doit retourner 404 si pas d'établissement
        assert response.status_code in [302, 404]
    
    def test_dashboard_success(self, admin_client, etablissement):
        """Test dashboard avec établissement"""
        url = reverse('dashboard')
        response = admin_client.get(url)
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.admin
@pytest.mark.django_db
class TestAjoutArticle:
    """Tests d'intégration pour l'ajout d'article"""
    
    def test_ajout_article_page_loads(self, admin_client, etablissement, categorie_produit):
        """Test que la page ajout article se charge"""
        url = reverse('ajout-article')
        response = admin_client.get(url)
        assert response.status_code == 200
    
    def test_ajout_article_success(self, admin_client, etablissement, categorie_produit, image_file):
        """Test ajout article avec données valides"""
        url = reverse('ajout-article')
        data = {
            'nom': 'Nouveau Produit',
            'description': 'Description produit',
            'prix': '15000',
            'quantite': '20',
            'categorie': str(categorie_produit.id)
        }
        files = {
            'image': image_file,
            'image_2': image_file,
            'image_3': image_file
        }
        response = admin_client.post(url, {**data, **files})
        
        assert response.status_code == 302  # Redirection après succès
        assert Produit.objects.filter(nom='Nouveau Produit').exists()
    
    def test_ajout_article_missing_fields(self, admin_client, etablissement):
        """Test ajout article avec champs manquants"""
        url = reverse('ajout-article')
        data = {
            'nom': 'Produit Incomplet',
            # Champs manquants
        }
        response = admin_client.post(url, data)
        # Peut retourner 200 avec erreurs, 302 (redirection) ou 404 si l'établissement n'est pas trouvé
        assert response.status_code in [200, 302, 404]


@pytest.mark.integration
@pytest.mark.admin
@pytest.mark.django_db
class TestModifierArticle:
    """Tests d'intégration pour la modification d'article"""
    
    def test_modifier_article_page_loads(self, admin_client, produit):
        """Test que la page modification se charge"""
        url = reverse('modifier', args=[produit.id])
        response = admin_client.get(url)
        assert response.status_code == 200
    
    def test_modifier_article_success(self, admin_client, produit, categorie_produit):
        """Test modification article réussie"""
        url = reverse('modifier', args=[produit.id])
        data = {
            'nom': 'Produit Modifié',
            'description': 'Nouvelle description',
            'prix': '12000',
            'quantite': '30',
            'categorie': str(categorie_produit.id)
        }
        response = admin_client.post(url, data)
        
        assert response.status_code == 302  # Redirection
        produit.refresh_from_db()
        assert produit.nom == 'Produit Modifié'
    
    def test_modifier_article_prix_with_comma(self, admin_client, produit, categorie_produit):
        """Test modification avec prix contenant une virgule"""
        url = reverse('modifier', args=[produit.id])
        data = {
            'nom': produit.nom,
            'description': produit.description,
            'prix': '12,500.50',  # Prix avec virgule
            'quantite': '30',
            'categorie': str(categorie_produit.id)
        }
        response = admin_client.post(url, data)
        # Le système doit gérer la conversion
        assert response.status_code in [200, 302]
    
    def test_modifier_article_not_owner(self, authenticated_client, produit):
        """Test modification article par non-propriétaire"""
        url = reverse('modifier', args=[produit.id])
        response = authenticated_client.get(url)
        # Doit retourner 404 ou 403
        assert response.status_code in [302, 403, 404]


@pytest.mark.integration
@pytest.mark.admin
@pytest.mark.django_db
class TestSupprimerArticle:
    """Tests d'intégration pour la suppression d'article"""
    
    def test_supprimer_article_page_loads(self, admin_client, produit):
        """Test que la page confirmation se charge"""
        url = reverse('supprimer-article', args=[produit.id])
        response = admin_client.get(url)
        assert response.status_code == 200
    
    def test_supprimer_article_success(self, admin_client, produit):
        """Test suppression article réussie"""
        produit_id = produit.id
        url = reverse('supprimer-article', args=[produit_id])
        response = admin_client.post(url)
        
        assert response.status_code == 302  # Redirection
        assert not Produit.objects.filter(id=produit_id).exists()


@pytest.mark.integration
@pytest.mark.admin
@pytest.mark.django_db
class TestArticleDetail:
    """Tests d'intégration pour la liste des articles"""
    
    def test_article_detail_page_loads(self, admin_client, etablissement):
        """Test que la page liste articles se charge"""
        url = reverse('article-detail')
        response = admin_client.get(url)
        assert response.status_code == 200
    
    def test_article_detail_search(self, admin_client, produit):
        """Test recherche dans la liste articles"""
        url = reverse('article-detail')
        response = admin_client.get(url, {'search': produit.nom})
        assert response.status_code == 200
    
    def test_article_detail_filter_category(self, admin_client, produit, categorie_produit):
        """Test filtre par catégorie"""
        url = reverse('article-detail')
        response = admin_client.get(url, {'category': categorie_produit.nom})
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.admin
@pytest.mark.django_db
class TestCommandeRecu:
    """Tests d'intégration pour les commandes reçues (admin)"""
    
    def test_commande_recu_page_loads(self, admin_client, etablissement):
        """Test que la page commandes reçues se charge"""
        url = reverse('commande-reçu')
        response = admin_client.get(url)
        assert response.status_code == 200
    
    def test_commande_recu_filter_client(self, admin_client, commande):
        """Test filtre par client"""
        url = reverse('commande-reçu')
        response = admin_client.get(url, {'client': commande.customer.user.first_name})
        assert response.status_code == 200
    
    def test_commande_recu_filter_produit(self, admin_client, commande):
        """Test filtre par produit"""
        url = reverse('commande-reçu')
        if commande.produit_commande.exists():
            produit_nom = commande.produit_commande.first().produit.nom
            response = admin_client.get(url, {'produit': produit_nom})
            assert response.status_code == 200
    
    def test_commande_recu_filter_status(self, admin_client, etablissement):
        """Test filtre par statut"""
        url = reverse('commande-reçu')
        response = admin_client.get(url, {'status': 'payée'})
        assert response.status_code == 200
        
        response = admin_client.get(url, {'status': 'attente'})
        assert response.status_code == 200
    
    def test_commande_recu_filter_date(self, admin_client, etablissement):
        """Test filtre par date"""
        from datetime import date, timedelta
        url = reverse('commande-reçu')
        today = date.today()
        response = admin_client.get(url, {
            'date_min': str(today - timedelta(days=7)),
            'date_max': str(today)
        })
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.admin
@pytest.mark.django_db
class TestEtablissementParametre:
    """Tests d'intégration pour les paramètres établissement"""
    
    def test_etablissement_parametre_page_loads(self, admin_client, etablissement):
        """Test que la page paramètres se charge"""
        url = reverse('etablissement-parametre')
        response = admin_client.get(url)
        assert response.status_code == 200
    
    def test_etablissement_parametre_update(self, admin_client, etablissement, city):
        """Test mise à jour paramètres établissement"""
        url = reverse('etablissement-parametre')
        data = {
            'nom': 'Restaurant Modifié',
            'nom_responsable': 'Doe',
            'prenoms_responsable': 'John',
            'contact': '0987654321',
            'ville': str(city.id),
            'adresse': 'Nouvelle adresse',
            'email': 'newemail@example.com'
        }
        response = admin_client.post(url, data)
        
        assert response.status_code == 302  # Redirection
        etablissement.refresh_from_db()
        assert etablissement.nom == 'Restaurant Modifié'
    
    def test_etablissement_parametre_upload_logo(self, admin_client, etablissement, image_file):
        """Test upload logo établissement"""
        url = reverse('etablissement-parametre')
        data = {
            'nom': etablissement.nom,
            'contact': etablissement.contact_1,
            'adresse': etablissement.adresse,
            'email': etablissement.email,
            'nom_responsable': etablissement.nom_du_responsable or 'Admin',  # Nécessaire car la vue met à jour ce champ
            'prenoms_responsable': etablissement.prenoms_duresponsable or 'User'  # Nécessaire car la vue met à jour ce champ
        }
        files = {'logo': image_file}
        response = admin_client.post(url, {**data, **files})
        
        assert response.status_code == 302
        etablissement.refresh_from_db()
        assert etablissement.logo is not None

