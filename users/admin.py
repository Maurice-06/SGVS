from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile

# Définition pour lier le profil à l'utilisateur de Django
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profils et Rôles'

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)

# Désenregistrer le modèle User par défaut et l'enregistrer avec notre personnalisation
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Enregistrer le modèle UserProfile aussi (facultatif mais utile)
admin.site.register(UserProfile)
