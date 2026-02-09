# ventes/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Dashboards (métier)
    path('caissier/', views.caissier_dashboard, name='caissier_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('gerant/', views.gerant_dashboard, name='gerant_dashboard'),
    
    # Fonctionnalités spécifiques aux ventes
    path('pos/', views.point_of_sale, name='point_of_sale'),
    path('api/search-product/', views.search_product, name='search_product'),
    path('api/add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('api/finalize-sale/', views.finalize_sale, name='finalize_sale'),
    path('sales-history/', views.sales_history, name='sales_history'),
    path('daily-report/', views.daily_report, name='daily_report'),
    path('monthly-report/', views.monthly_report, name='monthly_report'),
    
    path('users/', views.manage_users_list, name='manage_users_list'),
    path('users/create/', views.create_user, name='create_user'),
    path('users/manage/<str:role>/', views.manage_users, name='manage_users'),
    path('users/<int:user_id>/update/', views.update_user, name='update_user'),
    path('users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('users/export/', views.export_users, name='export_users'),
    
    path('products/', views.manage_products_list, name='manage_products_list'),
    path('products/create/', views.create_product, name='create_product'),
    path('products/<int:product_id>/update/', views.update_product, name='update_product'),
    path('products/<int:product_id>/delete/', views.delete_product, name='delete_product'),
    path('products/reorder/<int:product_id>/', views.reorder_product, name='reorder_product'),
    
    # Profil utilisateur
    path('profile/', views.user_profile, name='user_profile'),
    
    # Autres
    path('settings/', views.system_settings, name='system_settings'),
    path('settings/tax/', views.tax_config, name='tax_config'),
    path('backup/', views.backup_database, name='backup_database'),
    path('reports/export/', views.export_reports, name='export_reports'),
    path('maintenance/', views.maintenance_mode, name='maintenance_mode'),
]
