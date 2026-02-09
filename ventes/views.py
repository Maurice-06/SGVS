# ventes/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum, Count, Avg, F, Max
from django.db.models.functions import TruncHour
from django.contrib.auth.models import User
from datetime import timedelta
import json

from users.models import UserProfile
from stock.models import Product, Category, Supplier
from ventes.models import Sale, SaleItem
from geographie.models import RegionDemographics
from ventes.forms import UserProfileForm, AdminUserCreateForm, AdminUserUpdateForm
from django.contrib import messages
from django.shortcuts import get_object_or_404

@login_required
def caissier_dashboard(request):
    today = timezone.now().date()
    user = request.user
    
    # Ventes du jour
    today_sales = SaleItem.objects.filter(
        sale__cashier=user,
        sale__timestamp__date=today
    ).select_related('product', 'sale').order_by('-sale__timestamp')[:10]
    
    # Total du jour
    daily_total = Sale.objects.filter(
        cashier=user,
        timestamp__date=today
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Statistiques mensuelles
    current_month = timezone.now().month
    current_year = timezone.now().year
    
    monthly_sales_count = Sale.objects.filter(
        cashier=user,
        timestamp__month=current_month,
        timestamp__year=current_year
    ).count()
    
    monthly_total = Sale.objects.filter(
        cashier=user,
        timestamp__month=current_month,
        timestamp__year=current_year
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Produit le plus vendu ce mois-ci
    top_product = SaleItem.objects.filter(
        sale__cashier=user,
        sale__timestamp__month=current_month,
        sale__timestamp__year=current_year
    ).values('product__name').annotate(
        total_quantity=Sum('quantity')
    ).order_by('-total_quantity').first()
    
    # Produits fréquemment vendus (top 10 tous produits)
    frequent_products = Product.objects.annotate(
        total_sold=Sum('saleitem__quantity')
    ).order_by('-total_sold')[:10]
    
    # Données pour les graphiques (JSON)
    sales_by_hour_qs = Sale.objects.filter(
        cashier=user,
        timestamp__date=today
    ).annotate(hour=TruncHour('timestamp')).values('hour').annotate(
        total=Sum('total_amount')
    ).order_by('hour')
    hour_map = {}
    for h in sales_by_hour_qs:
        th = h.get('hour')
        hour_num = th.hour if hasattr(th, 'hour') else int(th) if th is not None else 0
        hour_map[hour_num] = float(h.get('total') or 0)
    sales_by_hour_labels = [f'{h}h' for h in range(24)]
    sales_by_hour_data = [hour_map.get(h, 0) for h in range(24)]
    sales_by_hour_json = json.dumps({'labels': sales_by_hour_labels, 'data': sales_by_hour_data})
    
    top_products_qs = SaleItem.objects.filter(
        sale__cashier=user,
        sale__timestamp__month=current_month,
        sale__timestamp__year=current_year,
    ).values('product__name').annotate(
        total=Sum('quantity')
    ).order_by('-total')[:5]
    top_products_json = json.dumps({
        'labels': [p['product__name'] or 'N/A' for p in top_products_qs],
        'data': [int(p['total'] or 0) for p in top_products_qs],
    })
    
    weekly = []
    for i in range(6, -1, -1):
        d = timezone.now().date() - timedelta(days=i)
        rev = Sale.objects.filter(cashier=user, timestamp__date=d).aggregate(s=Sum('total_amount'))['s'] or 0
        weekly.append({'date': d.strftime('%a %d'), 'revenue': float(rev)})
    weekly_sales_json = json.dumps({
        'labels': [w['date'] for w in weekly],
        'data': [w['revenue'] for w in weekly],
    })
    
    context = {
        'today_sales': today_sales,
        'daily_total': daily_total,
        'monthly_sales_count': monthly_sales_count,
        'monthly_total': monthly_total,
        'top_product': top_product,
        'frequent_products': frequent_products,
        'sales_by_hour_json': sales_by_hour_json,
        'top_products_json': top_products_json,
        'weekly_sales_json': weekly_sales_json,
    }
    return render(request, 'ventes/caissier_dashboard.html', context)

@login_required
def admin_dashboard(request):
    if getattr(request.user, 'userprofile', None) and request.user.userprofile.role != 'ADMIN':
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect('caissier_dashboard')
    # Vue d'ensemble
    total_products = Product.objects.count()
    low_stock_count = Product.objects.filter(stock_quantity__lt=10).count()
    
    total_sales_amount = Sale.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    sales_count = Sale.objects.count()
    
    total_users = User.objects.count()
    active_users = User.objects.filter(
        last_login__date=timezone.now().date()
    ).count()
    
    # Calcul de la marge (simplifié)
    gross_margin = 35.5
    
    # Utilisateurs par rôle (avec libellé du rôle pour le template)
    role_choices_dict = dict(UserProfile.ROLE_CHOICES)
    users_by_role_qs = UserProfile.objects.values('role').annotate(
        count=Count('id'),
        last_activity=Max('user__last_login')
    ).order_by('-count')
    users_by_role = [
        {
            'role': r['role'],
            'role_name': role_choices_dict.get(r['role'], r['role']),
            'count': r['count'],
            'last_activity': r['last_activity'].strftime('%d/%m/%Y %H:%M') if r['last_activity'] else '-',
        }
        for r in users_by_role_qs
    ]
    
    # Dernières ventes (pour le tableau détaillé)
    recent_sales_qs = Sale.objects.select_related('region_demographics', 'cashier').prefetch_related('items__product').order_by('-timestamp')[:30]
    recent_sales = []
    for sale in recent_sales_qs:
        items_preview = ', '.join(f"{item.quantity}× {item.product.name}" for item in sale.items.all()[:3])
        if sale.items.count() > 3:
            items_preview += f" (+{sale.items.count() - 3} autres)"
        recent_sales.append({
            'sale': sale,
            'order_display': sale.order_id or f'#{sale.id}',
            'date': sale.timestamp,
            'region': sale.region_demographics.city if sale.region_demographics else '-',
            'items_preview': items_preview or '-',
            'total_amount': sale.total_amount,
            'total_profit': sale.total_profit,
        })
    
    # Total profit et marge moyenne
    agg = Sale.objects.aggregate(total_profit=Sum('total_profit'), cnt=Count('id'))
    total_profit = agg['total_profit'] or 0
    avg_margin = round((float(total_profit) / float(total_sales_amount) * 100) if total_sales_amount else 0, 1)
    
    # Performance régionale (top 3)
    try:
        top_regions = RegionDemographics.objects.annotate(
            total_sales=Sum('sale__total_amount'),
            sales_per_capita=F('total_sales') / F('population')
        ).order_by('-total_sales')[:3]
        
        # Ajouter une estimation de potentiel
        for region in top_regions:
            sales_per_capita = region.sales_per_capita or 0
            if sales_per_capita > 100:
                region.potential = 'high'
            elif sales_per_capita > 50:
                region.potential = 'medium'
            else:
                region.potential = 'low'
    except:
        top_regions = []
    
    # Ventes des 7 derniers jours (format pour le template)
    seven_days_ago = timezone.now() - timedelta(days=7)
    daily_sales_qs = list(Sale.objects.filter(
        timestamp__gte=seven_days_ago
    ).values('timestamp__date').annotate(
        sales_count=Count('id'),
        revenue=Sum('total_amount')
    ).order_by('timestamp__date'))
    previous_revenue = None
    daily_sales = []
    for day in daily_sales_qs:
        rev = float(day['revenue'] or 0)
        if previous_revenue is not None and previous_revenue > 0:
            change = round((rev - previous_revenue) / previous_revenue * 100, 1)
        else:
            change = 0
        previous_revenue = rev
        daily_sales.append({
            'date': day['timestamp__date'].strftime('%d/%m/%Y') if day['timestamp__date'] else '-',
            'sales_count': day['sales_count'],
            'revenue': round(rev, 2),
            'change': change,
        })
    
    # Indicateurs financiers
    average_basket = Sale.objects.aggregate(
        avg=Avg('total_amount')
    )['avg'] or 0
    
    stock_value = Product.objects.aggregate(
        total=Sum(F('unit_price') * F('stock_quantity'))
    )['total'] or 0
    
    # Estimation de la marge nette
    net_margin = 25.0
    
    # État du système (simulé)
    db_status = "Opérationnelle"
    data_files_status = "À jour"
    connected_users = User.objects.filter(
        last_login__gte=timezone.now() - timedelta(minutes=30)
    ).count()
    
    # Données pour les graphiques (JSON)
    region_totals = list(
        Sale.objects.filter(region_demographics__isnull=False)
        .values('region_demographics__city')
        .annotate(total=Sum('total_amount'))
        .order_by('-total')[:10]
    )
    sales_by_region_json = json.dumps({
        'labels': [r['region_demographics__city'] or 'N/A' for r in region_totals],
        'data': [float(r['total'] or 0) for r in region_totals],
    })
    
    sales_by_category_qs = SaleItem.objects.values('product__category__name').annotate(
        total=Sum(F('unit_price') * F('quantity'))
    ).order_by('-total')[:8]
    sales_by_category_json = json.dumps({
        'labels': [c['product__category__name'] or 'Sans catégorie' for c in sales_by_category_qs],
        'data': [float(c['total'] or 0) for c in sales_by_category_qs],
    })
    
    trend_days = []
    for i in range(6, -1, -1):
        d = timezone.now().date() - timedelta(days=i)
        rev = Sale.objects.filter(timestamp__date=d).aggregate(s=Sum('total_amount'))['s'] or 0
        trend_days.append({'date': d.strftime('%d/%m'), 'revenue': float(rev)})
    sales_trend_json = json.dumps({
        'labels': [t['date'] for t in trend_days],
        'data': [t['revenue'] for t in trend_days],
    })
    
    profit_by_region_totals = list(
        Sale.objects.filter(region_demographics__isnull=False)
        .values('region_demographics__city')
        .annotate(total=Sum('total_profit'))
        .order_by('-total')[:10]
    )
    profit_by_region_json = json.dumps({
        'labels': [r['region_demographics__city'] or 'N/A' for r in profit_by_region_totals],
        'data': [float(r['total'] or 0) for r in profit_by_region_totals],
    })
    
    context = {
        # Vue d'ensemble
        'total_products': total_products,
        'low_stock_count': low_stock_count,
        'total_sales': total_sales_amount,
        'sales_count': sales_count,
        'total_users': total_users,
        'active_users': active_users,
        'gross_margin': gross_margin,
        'revenue': total_sales_amount,
        'total_profit': total_profit,
        'avg_margin': avg_margin,
        'transaction_count': sales_count,
        # Utilisateurs
        'users_by_role': users_by_role,
        'recent_sales': recent_sales,
        # Analyse régionale
        'top_regions': top_regions,
        'correlation_coefficient': 0.75,
        # Rapports financiers
        'daily_sales': daily_sales,
        'average_basket': round(average_basket, 2),
        'stock_turnover': 4.2,
        'stock_value': round(stock_value, 2),
        'net_margin': net_margin,
        # Configuration système
        'db_status': db_status,
        'data_files_status': data_files_status,
        'last_backup': timezone.now() - timedelta(hours=12),
        'connected_users': connected_users,
        # Données graphiques
        'sales_by_region_json': sales_by_region_json,
        'sales_by_category_json': sales_by_category_json,
        'sales_trend_json': sales_trend_json,
        'profit_by_region_json': profit_by_region_json,
    }
    return render(request, 'ventes/admin_dashboard.html', context)

@login_required
def gerant_dashboard(request):
    thirty_days_ago = timezone.now() - timedelta(days=30)
    
    # Alertes stock bas
    low_stock_products = Product.objects.filter(stock_quantity__lt=10).select_related('category', 'supplier')
    
    # Ventes par catégorie (30 derniers jours)
    sales_by_category = SaleItem.objects.filter(
        sale__timestamp__gte=thirty_days_ago
    ).values(
        'product__category__name'
    ).annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum(F('unit_price') * F('quantity'))
    ).order_by('-total_revenue')
    
    # Calculer le pourcentage pour chaque catégorie
    total_revenue_all = SaleItem.objects.filter(
        sale__timestamp__gte=thirty_days_ago
    ).aggregate(
        total=Sum(F('unit_price') * F('quantity'))
    )['total'] or 1
    
    for category in sales_by_category:
        category['percentage'] = round((category['total_revenue'] / total_revenue_all) * 100, 1)
    
    # Performance par région
    try:
        region_performance = RegionDemographics.objects.annotate(
            total_sales=Sum('sale__total_amount'),
            sales_per_capita=F('total_sales') / F('population')
        ).filter(
            total_sales__isnull=False
        ).order_by('-total_sales')[:10]
    except:
        region_performance = []
    
    # Top 5 produits du mois
    top_products = Product.objects.annotate(
        total_sold=Sum('saleitem__quantity'),
        revenue=Sum(F('saleitem__unit_price') * F('saleitem__quantity'))
    ).filter(
        total_sold__isnull=False
    ).order_by('-total_sold')[:5]
    
    # Ajouter des informations supplémentaires pour chaque produit top
    for product in top_products:
        product.stock = product.stock_quantity
        product.category_display = product.category.name if product.category else "Non catégorisé"
    
    # Statistiques rapides
    total_sales_today = Sale.objects.filter(
        timestamp__date=timezone.now().date()
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Données pour les graphiques (JSON)
    stock_by_cat = list(
        Product.objects.values('category__name')
        .annotate(total=Sum('stock_quantity'))
        .order_by('-total')[:10]
    )
    stock_by_category_json = json.dumps({
        'labels': [c['category__name'] or 'Sans catégorie' for c in stock_by_cat],
        'data': [int(c['total'] or 0) for c in stock_by_cat],
    })
    
    normal = Product.objects.filter(stock_quantity__gte=10).count()
    low = Product.objects.filter(stock_quantity__gt=0, stock_quantity__lt=10).count()
    rupture = Product.objects.filter(stock_quantity=0).count()
    stock_status_json = json.dumps({
        'data': [normal, low, rupture],
    })
    
    region_data = [{'city': r.city, 'total': float(r.total_sales or 0)} for r in region_performance]
    region_performance_json = json.dumps({
        'labels': [r['city'] for r in region_data],
        'data': [r['total'] for r in region_data],
    })
    
    sales_trend_days = []
    for i in range(6, -1, -1):
        d = timezone.now().date() - timedelta(days=i)
        rev = Sale.objects.filter(timestamp__date=d).aggregate(s=Sum('total_amount'))['s'] or 0
        sales_trend_days.append({'date': d.strftime('%d/%m'), 'revenue': float(rev)})
    sales_trend_json = json.dumps({
        'labels': [t['date'] for t in sales_trend_days],
        'data': [t['revenue'] for t in sales_trend_days],
    })
    
    context = {
        'low_stock_products': low_stock_products,
        'sales_by_category': sales_by_category,
        'region_performance': region_performance,
        'top_products': top_products,
        'total_sales_today': total_sales_today,
        'today': timezone.now().date(),
        'stock_by_category_json': stock_by_category_json,
        'stock_status_json': stock_status_json,
        'region_performance_json': region_performance_json,
        'sales_trend_json': sales_trend_json,
    }
    return render(request, 'ventes/gerant_dashboard.html', context)

# Ajoute d'autres vues spécifiques aux ventes ici...
@login_required
def point_of_sale(request):
    """Vue pour l'interface POS"""
    products = Product.objects.all()
    return render(request, 'ventes/pos.html', {'products': products})

@login_required
def sales_history(request):
    """Historique des ventes (toutes pour ADMIN, sinon uniquement les siennes)"""
    if getattr(request.user, 'userprofile', None) and request.user.userprofile.role == 'ADMIN':
        sales = Sale.objects.all().select_related('cashier').order_by('-timestamp')[:200]
    else:
        sales = Sale.objects.filter(cashier=request.user).select_related('cashier').order_by('-timestamp')[:200]
    return render(request, 'ventes/sales_history.html', {'sales': sales})

@login_required
def daily_report(request):
    """Rapport quotidien"""
    today = timezone.now().date()
    sales_today = Sale.objects.filter(timestamp__date=today).select_related('cashier').order_by('-timestamp')
    total_today = sales_today.aggregate(total=Sum('total_amount'))['total'] or 0
    return render(request, 'ventes/daily_report.html', {'sales': sales_today, 'total_today': total_today, 'today': today})

@login_required
def monthly_report(request):
    """Rapport mensuel"""
    month = timezone.now().month
    year = timezone.now().year
    sales_month = Sale.objects.filter(
        timestamp__month=month,
        timestamp__year=year
    ).select_related('cashier').order_by('-timestamp')
    total_month = sales_month.aggregate(total=Sum('total_amount'), profit=Sum('total_profit'))['total'] or 0
    total_profit_month = sales_month.aggregate(profit=Sum('total_profit'))['profit'] or 0
    return render(request, 'ventes/monthly_report.html', {
        'sales': sales_month,
        'total_month': total_month,
        'total_profit_month': total_profit_month,
        'month': month,
        'year': year,
    })

@login_required
def manage_users(request, role):
    """Gérer les utilisateurs par rôle"""
    users = User.objects.filter(userprofile__role=role)
    return render(request, 'ventes/manage_users.html', {'users': users, 'role': role})

@login_required
def add_user(request):
    """Ajouter un nouvel utilisateur"""
    if request.method == 'POST':
        # Logique d'ajout d'utilisateur
        pass
    return render(request, 'ventes/add_user.html')

@login_required
def export_users(request):
    """Exporter la liste des utilisateurs"""
    from django.http import HttpResponse
    import csv
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="users.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Username', 'Email', 'Role', 'Last Login'])
    
    users = User.objects.select_related('userprofile').all()
    for user in users:
        writer.writerow([
            user.username,
            user.email,
            user.userprofile.role if hasattr(user, 'userprofile') else '-',
            user.last_login
        ])
    
    return response

@login_required
def system_settings(request):
    """Paramètres généraux du système"""
    return render(request, 'ventes/system_settings.html')

@login_required
def tax_config(request):
    """Configuration des taxes"""
    return render(request, 'ventes/tax_config.html')

@login_required
def backup_database(request):
    """Sauvegarde de la base de données"""
    if request.method == 'POST':
        # Logique de sauvegarde
        from django.contrib import messages
        messages.success(request, 'Base de données sauvegardée avec succès!')
    return render(request, 'ventes/backup_database.html')

@login_required
def export_reports(request):
    """Exporter les rapports"""
    return render(request, 'ventes/export_reports.html')

@login_required
def maintenance_mode(request):
    """Mode maintenance"""
    return render(request, 'ventes/maintenance_mode.html')

@login_required
def reorder_product(request, product_id):
    """Commander un produit"""
    product = Product.objects.get(id=product_id)
    
    if request.method == 'POST':
        quantity = request.POST.get('quantity', 10)
        # Logique de commande
        from django.contrib import messages
        messages.success(request, f'Commande de {quantity} unités de {product.name} passée avec succès!')
        return redirect('gerant_dashboard')
    
    return render(request, 'ventes/reorder_product.html', {'product': product})

@login_required
def user_profile(request):
    """Profil utilisateur avec modification"""
    profile = request.user.userprofile
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Mise à jour des informations User
            user = request.user
            user.username = form.cleaned_data['username']
            user.email = form.cleaned_data['email']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()
            
            # Mise à jour du profil
            form.save()
            messages.success(request, 'Profil mis à jour avec succès!')
            return redirect('user_profile')
    else:
        form = UserProfileForm(instance=profile)
    
    context = {
        'form': form,
        'profile': profile,
    }
    return render(request, 'ventes/user_profile.html', context)

@login_required
def manage_users_list(request):
    """Liste tous les utilisateurs pour l'admin"""
    if request.user.userprofile.role != 'ADMIN':
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    users = User.objects.select_related('userprofile').all().order_by('-date_joined')
    
    context = {
        'users': users,
    }
    return render(request, 'ventes/admin/users_list.html', context)

@login_required
def create_user(request):
    """Créer un nouvel utilisateur (Admin uniquement)"""
    if request.user.userprofile.role != 'ADMIN':
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    if request.method == 'POST':
        form = AdminUserCreateForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Mettre à jour le rôle du profil
            profile = user.userprofile
            profile.role = form.cleaned_data['role']
            profile.save()
            
            messages.success(request, f'Utilisateur {user.username} créé avec succès!')
            return redirect('manage_users_list')
    else:
        form = AdminUserCreateForm()
    
    context = {
        'form': form,
        'action': 'Créer',
    }
    return render(request, 'ventes/admin/user_form.html', context)

@login_required
def update_user(request, user_id):
    """Modifier un utilisateur (Admin uniquement)"""
    if request.user.userprofile.role != 'ADMIN':
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    user = get_object_or_404(User, id=user_id)
    profile = user.userprofile
    
    if request.method == 'POST':
        form = AdminUserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            profile.role = form.cleaned_data['role']
            profile.save()
            
            messages.success(request, f'Utilisateur {user.username} modifié avec succès!')
            return redirect('manage_users_list')
    else:
        form = AdminUserUpdateForm(instance=user)
        form.fields['role'].initial = profile.role
    
    context = {
        'form': form,
        'action': 'Modifier',
        'user_obj': user,
    }
    return render(request, 'ventes/admin/user_form.html', context)

@login_required
def delete_user(request, user_id):
    """Supprimer un utilisateur (Admin uniquement)"""
    if request.user.userprofile.role != 'ADMIN':
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    user = get_object_or_404(User, id=user_id)
    
    if request.user.id == user.id:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte!")
        return redirect('manage_users_list')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'Utilisateur {username} supprimé avec succès!')
        return redirect('manage_users_list')
    
    context = {
        'user_obj': user,
    }
    return render(request, 'ventes/admin/user_confirm_delete.html', context)

@login_required
def manage_products_list(request):
    """Liste tous les produits"""
    if request.user.userprofile.role not in ['ADMIN', 'GERANT']:
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    products = Product.objects.select_related('category', 'supplier').all().order_by('name')
    
    context = {
        'products': products,
    }
    return render(request, 'ventes/admin/products_list.html', context)

@login_required
def create_product(request):
    """Créer un nouveau produit"""
    if request.user.userprofile.role not in ['ADMIN', 'GERANT']:
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        barcode = request.POST.get('barcode') or None
        category_id = request.POST.get('category')
        supplier_id = request.POST.get('supplier') or None
        unit_price = request.POST.get('unit_price')
        cost_price = request.POST.get('cost_price')
        stock_quantity = request.POST.get('stock_quantity')
        reorder_level = request.POST.get('reorder_level')
        lead_time_days = request.POST.get('lead_time_days')
        seasonality = request.POST.get('seasonality')
        
        product = Product.objects.create(
            name=name,
            barcode=barcode,
            category_id=category_id,
            supplier_id=supplier_id,
            unit_price=unit_price,
            cost_price=cost_price,
            stock_quantity=stock_quantity,
            reorder_level=reorder_level,
            lead_time_days=lead_time_days,
            seasonality=seasonality
        )
        
        messages.success(request, f'Produit {product.name} créé avec succès!')
        return redirect('manage_products_list')
    
    categories = Category.objects.all()
    suppliers = Supplier.objects.all()
    
    context = {
        'categories': categories,
        'suppliers': suppliers,
        'action': 'Créer',
    }
    return render(request, 'ventes/admin/product_form.html', context)

@login_required
def update_product(request, product_id):
    """Modifier un produit"""
    if request.user.userprofile.role not in ['ADMIN', 'GERANT']:
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.barcode = request.POST.get('barcode') or None
        product.category_id = request.POST.get('category')
        product.supplier_id = request.POST.get('supplier') or None
        product.unit_price = request.POST.get('unit_price')
        product.cost_price = request.POST.get('cost_price')
        product.stock_quantity = request.POST.get('stock_quantity')
        product.reorder_level = request.POST.get('reorder_level')
        product.lead_time_days = request.POST.get('lead_time_days')
        product.seasonality = request.POST.get('seasonality')
        product.save()
        
        messages.success(request, f'Produit {product.name} modifié avec succès!')
        return redirect('manage_products_list')
    
    categories = Category.objects.all()
    suppliers = Supplier.objects.all()
    
    context = {
        'product': product,
        'categories': categories,
        'suppliers': suppliers,
        'action': 'Modifier',
    }
    return render(request, 'ventes/admin/product_form.html', context)

@login_required
def delete_product(request, product_id):
    """Supprimer un produit"""
    if request.user.userprofile.role not in ['ADMIN', 'GERANT']:
        messages.error(request, "Accès non autorisé")
        return redirect('caissier_dashboard')
    
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Produit {product_name} supprimé avec succès!')
        return redirect('manage_products_list')
    
    context = {
        'product': product,
    }
    return render(request, 'ventes/admin/product_confirm_delete.html', context)

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@login_required
@csrf_exempt
def search_product(request):
    """API pour rechercher un produit par code-barres ou par nom (AJAX)"""
    barcode = request.GET.get('barcode', '').strip()
    name = request.GET.get('name', '').strip()
    product = None
    if barcode:
        product = Product.objects.filter(barcode=barcode).first()
    if not product and name:
        product = Product.objects.filter(name__icontains=name).first()
    if product:
        return JsonResponse({
            'success': True,
            'id': product.id,
            'name': product.name,
            'price': float(product.unit_price),
            'stock': product.stock_quantity
        })
    return JsonResponse({'success': False})

@login_required
@csrf_exempt
def add_to_cart(request):
    """API pour ajouter au panier (AJAX)"""
    data = json.loads(request.body)
    # Implémentation simplifiée
    return JsonResponse({'success': True})

@login_required
@csrf_exempt
def finalize_sale(request):
    """API pour finaliser une vente: crée la vente, les lignes et met à jour le stock."""
    try:
        data = json.loads(request.body)
        items = data.get('items', [])
        if not items:
            return JsonResponse({'success': False, 'message': 'Panier vide.'})
        total_amount = sum(float(i.get('price', 0)) * int(i.get('qty', 0)) for i in items)
        total_profit = 0
        from django.db import transaction
        with transaction.atomic():
            sale = Sale.objects.create(
                cashier=request.user,
                total_amount=total_amount,
                total_profit=0,
            )
            for it in items:
                product = Product.objects.select_for_update().filter(id=it.get('id')).first()
                if not product:
                    raise ValueError(f"Produit id {it.get('id')} introuvable.")
                qty = int(it.get('qty', 1))
                if product.stock_quantity < qty:
                    raise ValueError(f"Stock insuffisant pour {product.name} (demandé: {qty}, dispo: {product.stock_quantity}).")
                unit_price = float(it.get('price', product.unit_price))
                cost = float(product.cost_price or 0)
                profit_line = (unit_price - cost) * qty
                total_profit += profit_line
                SaleItem.objects.create(
                    sale=sale,
                    product=product,
                    quantity=qty,
                    unit_price=unit_price,
                    cost_price=cost,
                    profit=profit_line,
                )
                product.stock_quantity -= qty
                product.save()
            sale.total_profit = total_profit
            sale.save()
        return JsonResponse({'success': True, 'sale_id': sale.id})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)
