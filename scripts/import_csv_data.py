"""
Script pour importer les données CSV dans la base de données
Exécutez ce script avec: python manage.py shell < scripts/import_csv_data.py
"""

import csv
import os
from django.contrib.auth.models import User
from users.models import UserProfile
from stock.models import Category, Supplier, Product
from ventes.models import Sale, SaleItem
from geographie.models import RegionDemographics
from datetime import datetime
from decimal import Decimal

def import_regions():
    """Importer les données démographiques des régions"""
    print("Importation des données démographiques...")
    
    # Chemin relatif depuis la racine du projet
    csv_path = 'user_read_only_context/text_attachments/regions_demographics---Sheet1-ahsA5.csv'
    
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        count = 0
        for row in reader:
            RegionDemographics.objects.get_or_create(
                city=row['city'],
                defaults={
                    'region': row['region'],
                    'state': row['state'],
                    'population': int(row['population']),
                    'median_income': int(row['median_income']),
                    'urbanization_level': row['urbanization_level']
                }
            )
            count += 1
        print(f"✓ {count} régions importées")

def import_products():
    """Importer les informations produits"""
    print("Importation des produits...")
    
    csv_path = 'user_read_only_context/text_attachments/products_info---Sheet1-G37Me.csv'
    
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        count = 0
        for row in reader:
            # Créer ou récupérer la catégorie
            category, _ = Category.objects.get_or_create(
                name=row['product_category']
            )
            
            # Créer ou récupérer le fournisseur
            supplier, _ = Supplier.objects.get_or_create(
                name=row['supplier']
            )
            
            # Créer le produit s'il n'existe pas
            Product.objects.get_or_create(
                name=row['product_name'],
                defaults={
                    'category': category,
                    'supplier': supplier,
                    'unit_price': Decimal('50.00'),  # Prix par défaut
                    'cost_price': Decimal('30.00'),   # Prix de revient par défaut
                    'stock_quantity': 100,
                    'lead_time_days': int(row['lead_time_days']),
                    'reorder_level': int(row['reorder_level']),
                    'seasonality': row['seasonality']
                }
            )
            count += 1
        print(f"✓ {count} produits importés")

def import_sales():
    """Importer les données de ventes"""
    print("Importation des ventes...")
    
    csv_path = 'user_read_only_context/text_attachments/supermarket_sales_usa---Sheet1-BxTcu.csv'
    
    # Créer un utilisateur par défaut pour les ventes si nécessaire
    default_user, created = User.objects.get_or_create(
        username='caissier_import',
        defaults={
            'email': 'caissier@supermarche.com',
            'first_name': 'Caissier',
            'last_name': 'Import'
        }
    )
    if created:
        default_user.set_password('password123')
        default_user.save()
        profile = default_user.userprofile
        profile.role = 'CAISSIER'
        profile.save()
    
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        count = 0
        for row in reader:
            # Récupérer la région
            try:
                region = RegionDemographics.objects.get(city=row['city'])
            except RegionDemographics.DoesNotExist:
                region = None
            
            # Récupérer le produit
            try:
                product = Product.objects.get(name=row['product_name'])
            except Product.DoesNotExist:
                # Créer le produit s'il n'existe pas
                category, _ = Category.objects.get_or_create(name=row['product_category'])
                product = Product.objects.create(
                    name=row['product_name'],
                    category=category,
                    unit_price=Decimal(row['unit_price']),
                    cost_price=Decimal(row['cost_price']),
                    stock_quantity=100
                )
            
            # Créer la vente
            sale_date = datetime.strptime(row['date'], '%Y-%m-%d')
            
            sale = Sale.objects.create(
                order_id=row['order_id'],
                cashier=default_user,
                region_demographics=region,
                customer_segment=row['customer_segment'],
                promotion=row['promotion'] == 'Yes',
                store_size=row['store_size'],
                total_amount=Decimal(row['total_sales']),
                total_profit=Decimal(row['profit']),
                timestamp=sale_date
            )
            
            # Créer l'article de vente
            SaleItem.objects.create(
                sale=sale,
                product=product,
                quantity=int(row['units_sold']),
                unit_price=Decimal(row['unit_price']),
                cost_price=Decimal(row['cost_price']),
                profit=Decimal(row['profit'])
            )
            
            count += 1
        print(f"✓ {count} ventes importées")

# Exécuter les importations
if __name__ == '__main__':
    print("=== Début de l'importation des données CSV ===\n")
    
    try:
        import_regions()
        import_products()
        import_sales()
        
        print("\n=== Importation terminée avec succès! ===")
        print(f"Régions: {RegionDemographics.objects.count()}")
        print(f"Produits: {Product.objects.count()}")
        print(f"Ventes: {Sale.objects.count()}")
        
    except Exception as e:
        print(f"\n❌ Erreur lors de l'importation: {str(e)}")
        import traceback
        traceback.print_exc()
