"""
Tests unitaires pour les cron jobs
Tests boîte blanche : couverture instructions, branches
"""
import pytest
from django.utils.timezone import now
from datetime import timedelta
from customer.cron import CleanExpiredTokensCronJob
from customer.models import PasswordResetToken
from django.contrib.auth.models import User


@pytest.mark.unit
@pytest.mark.django_db
class TestCleanExpiredTokensCronJob:
    """Tests pour le cron job de nettoyage des tokens expirés"""
    
    def test_clean_expired_tokens(self, user):
        """Test nettoyage des tokens expirés"""
        # Supprimer tout token existant pour ce user (OneToOneField)
        PasswordResetToken.objects.filter(user=user).delete()
        
        # Créer un token valide avec un autre user
        user2 = User.objects.create_user(username='user2', email='user2@test.com', first_name='User', last_name='2')
        valid_token = PasswordResetToken.objects.create(
            user=user2,
            token='valid_token'
        )
        
        # Créer un token expiré pour le user principal
        expired_token = PasswordResetToken.objects.create(
            user=user,
            token='expired_token'
        )
        expired_token.created_at = now() - timedelta(hours=2)
        expired_token.save()
        
        # Exécuter le cron job
        cron_job = CleanExpiredTokensCronJob()
        cron_job.do()
        
        # Vérifier que seul le token expiré a été supprimé
        assert PasswordResetToken.objects.filter(token='valid_token').exists()
        assert not PasswordResetToken.objects.filter(token='expired_token').exists()
    
    def test_clean_no_expired_tokens(self, user):
        """Test quand aucun token n'est expiré"""
        valid_token1 = PasswordResetToken.objects.create(
            user=user,
            token='valid_token1'
        )
        
        # Créer un autre user pour un autre token
        user2 = User.objects.create_user(username='user2', email='user2@test.com')
        valid_token2 = PasswordResetToken.objects.create(
            user=user2,
            token='valid_token2'
        )
        
        initial_count = PasswordResetToken.objects.count()
        
        # Exécuter le cron job
        cron_job = CleanExpiredTokensCronJob()
        cron_job.do()
        
        # Vérifier qu'aucun token n'a été supprimé
        assert PasswordResetToken.objects.count() == initial_count
    
    def test_clean_all_expired_tokens(self, user):
        """Test quand tous les tokens sont expirés"""
        expired_token1 = PasswordResetToken.objects.create(
            user=user,
            token='expired1'
        )
        expired_token1.created_at = now() - timedelta(hours=2)
        expired_token1.save()
        
        user2 = User.objects.create_user(username='user2', email='user2@test.com')
        expired_token2 = PasswordResetToken.objects.create(
            user=user2,
            token='expired2'
        )
        expired_token2.created_at = now() - timedelta(hours=3)
        expired_token2.save()
        
        # Exécuter le cron job
        cron_job = CleanExpiredTokensCronJob()
        cron_job.do()
        
        # Vérifier que tous les tokens ont été supprimés
        assert PasswordResetToken.objects.count() == 0


