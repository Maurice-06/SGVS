from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    # 1. Définition des choix de rôles (DEPLACÉ DANS LA CLASSE)
    ROLE_CHOICES = (
        ('ADMIN', 'Administrateur'),
        ('GERANT', 'Gérant de Magasin'),
        ('CAISSIER', 'Caissier'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} - {self.role}'

# Signal pour créer automatiquement un UserProfile avec rôle par défaut 'CAISSIER' lors de la création d'un User
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance, role='CAISSIER')

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # Assurez-vous que le profil existe avant de le sauvegarder
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()