"""
Tests unitaires pour les modèles Website
Tests boîte blanche : couverture instructions, branches
"""
import pytest
from website.models import SiteInfo, Banniere, Appreciation, About, WhyChooseUs, Galerie, Horaire, Partenaire


@pytest.mark.unit
@pytest.mark.django_db
class TestSiteInfo:
    """Tests pour le modèle SiteInfo"""
    
    def test_site_info_creation(self, site_info):
        """Test création SiteInfo"""
        assert site_info.titre == 'CoolDeal'
        assert site_info.slogan == 'Meilleurs deals'
        assert site_info.status is True
    
    def test_site_info_str(self, site_info):
        """Test méthode __str__"""
        assert str(site_info) == site_info.titre


@pytest.mark.unit
@pytest.mark.django_db
class TestBanniere:
    """Tests pour le modèle Banniere"""
    
    def test_banniere_creation(self, banniere):
        """Test création Banniere"""
        assert banniere.titre == 'Bannière Test'
        assert banniere.status is True
    
    def test_banniere_str(self, banniere):
        """Test méthode __str__"""
        assert str(banniere) == banniere.titre


@pytest.mark.unit
@pytest.mark.django_db
class TestAppreciation:
    """Tests pour le modèle Appreciation"""
    
    def test_appreciation_creation(self, image_file):
        """Test création Appreciation"""
        appreciation = Appreciation.objects.create(
            titre='Test Appreciation',
            description='Description test',
            auteur='Auteur Test',
            role='Client',
            status=True
        )
        assert appreciation.titre == 'Test Appreciation'
        assert appreciation.auteur == 'Auteur Test'
        assert appreciation.status is True
    
    def test_appreciation_str(self, image_file):
        """Test méthode __str__"""
        appreciation = Appreciation.objects.create(
            titre='Test',
            description='Desc',
            auteur='Author',
            role='Role',
            status=True
        )
        assert str(appreciation) == 'Test'


@pytest.mark.unit
@pytest.mark.django_db
class TestAbout:
    """Tests pour le modèle About"""
    
    def test_about_creation(self, image_file):
        """Test création About"""
        about = About.objects.create(
            titre='À propos',
            sous_titre='Sous-titre',
            description='Description',
            image=image_file,
            status=True
        )
        assert about.titre == 'À propos'
        assert about.status is True
    
    def test_about_str(self, image_file):
        """Test méthode __str__"""
        about = About.objects.create(
            titre='Test',
            sous_titre='Sub',
            description='Desc',
            image=image_file,
            status=True
        )
        assert str(about) == 'Test'


@pytest.mark.unit
@pytest.mark.django_db
class TestWhyChooseUs:
    """Tests pour le modèle WhyChooseUs"""
    
    def test_why_choose_us_creation(self):
        """Test création WhyChooseUs"""
        why = WhyChooseUs.objects.create(
            titre='Pourquoi nous',
            description='Description',
            icon='zmdi-favorite',
            status=True
        )
        assert why.titre == 'Pourquoi nous'
        assert why.icon == 'zmdi-favorite'
        assert why.status is True
    
    def test_why_choose_us_str(self):
        """Test méthode __str__"""
        why = WhyChooseUs.objects.create(
            titre='Test',
            description='Desc',
            icon='zmdi-favorite',
            status=True
        )
        assert str(why) == 'Test'


@pytest.mark.unit
@pytest.mark.django_db
class TestGalerie:
    """Tests pour le modèle Galerie"""
    
    def test_galerie_creation(self, image_file):
        """Test création Galerie"""
        galerie = Galerie.objects.create(
            titre='Galerie Test',
            description='Description',
            image=image_file,
            status=True
        )
        assert galerie.titre == 'Galerie Test'
        assert galerie.status is True
    
    def test_galerie_str(self, image_file):
        """Test méthode __str__"""
        galerie = Galerie.objects.create(
            titre='Test',
            description='Desc',
            image=image_file,
            status=True
        )
        assert str(galerie) == 'Test'


@pytest.mark.unit
@pytest.mark.django_db
class TestHoraire:
    """Tests pour le modèle Horaire"""
    
    def test_horaire_creation(self):
        """Test création Horaire"""
        horaire = Horaire.objects.create(
            titre='Horaires',
            description='Description',
            status=True
        )
        assert horaire.titre == 'Horaires'
        assert horaire.status is True
    
    def test_horaire_str(self):
        """Test méthode __str__"""
        horaire = Horaire.objects.create(
            titre='Test',
            description='Desc',
            status=True
        )
        assert str(horaire) == 'Test'


@pytest.mark.unit
@pytest.mark.django_db
class TestPartenaire:
    """Tests pour le modèle Partenaire"""
    
    def test_partenaire_creation(self, image_file):
        """Test création Partenaire"""
        partenaire = Partenaire.objects.create(
            nom='Partenaire Test',
            description='Description',
            image=image_file,
            status=True
        )
        assert partenaire.nom == 'Partenaire Test'
        assert partenaire.status is True
    
    def test_partenaire_str(self, image_file):
        """Test méthode __str__"""
        partenaire = Partenaire.objects.create(
            nom='Test',
            description='Desc',
            image=image_file,
            status=True
        )
        assert str(partenaire) == 'Test'


