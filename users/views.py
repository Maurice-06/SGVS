from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import UserProfile


@login_required
def dashboard_redirect(request):
    "Redirection après login"
    print(f"DEBUG: Utilisateur: {request.user.username}")
    
    try:
        profile = request.user.userprofile
        print(f"DEBUG: Rôle trouvé: {profile.role}")
        
        if profile.role == 'ADMIN':
            print("DEBUG: Redirection vers admin")
            return redirect('/ventes/admin/')
        elif profile.role == 'GERANT':
            print("DEBUG: Redirection vers gerant")
            return redirect('/ventes/gerant/')
        elif profile.role == 'CAISSIER':
            print("DEBUG: Redirection vers caissier")
            return redirect('/ventes/caissier/')
        else:
            print(f"DEBUG: Rôle inconnu: {profile.role}")
            return HttpResponseForbidden("Rôle utilisateur non reconnu.")
            
    except UserProfile.DoesNotExist:
        print("DEBUG: Pas de profil - création avec rôle CAISSIER")
        UserProfile.objects.create(user=request.user, role='CAISSIER')
        return redirect('/ventes/caissier/')
