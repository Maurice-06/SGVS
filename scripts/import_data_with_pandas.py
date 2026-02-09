"""
Script pour importer les données CSV avec pandas
Utilisation: python manage.py shell < scripts/import_data_with_pandas.py
"""

import pandas as pd
import os
import sys
from datetime import datetime

# Configuration du chemin Django
import django
django.setup()

from ventes.models import Vente, Region
from stock.models import Product, Supplier, Category
from geographie.models import City, State

def import_regions_demographics():
    """Importe les données démographiques des régions"""
    print("Importation des régions et démographies...")
    
    # Lire le CSV avec pandas
    df = pd.read_csv('data/regions_demographics.csv')
    
    regions_created = 0
    states_created = 0
    cities_created = 0
    
    for _, row in df.iterrows():
        # Créer ou récupérer la région
        region, created = Region.objects.get_or_create(
            nom=row['region']
        )
        if created:
            regions_created += 1
        
        # Créer ou récupérer l'état
        state, created = State.objects.get_or_create(
            nom=row['state'],
            defaults={'region': region}
        )
        if created:
            states_created += 1
        
        # Créer ou récupérer la ville avec toutes les informations
        city, created = City.objects.get_or_create(
            nom=row['city'],
            state=state,
            defaults={
                'population': int(row['population']),
                'revenu_median': float(row['median_income']),
                'niveau_urbanisation': row['urbanization_level']
            }
        )
        if created:
            cities_created += 1
        elif not created:
            # Mettre à jour si existe déjà
            city.population = int(row['population'])
            city.revenu_median = float(row['median_income'])
            city.niveau_urbanisation = row['urbanization_level']
            city.save()
    
    print(f"✓ {regions_created} régions créées")
    print(f"✓ {states_created} états créés")
    print(f"✓ {cities_created} villes créées")
    print(f"Total: {df.shape[0]} enregistrements traités\n")

def import_products_info():
    """Importe les informations des produits"""
    print("Importation des produits...")
    
    df = pd.read_csv('data/products_info.csv')
    
    categories_created = 0
    suppliers_created = 0
    products_created = 0
    
    for _, row in df.iterrows():
        # Créer ou récupérer la catégorie
        category, created = Category.objects.get_or_create(
            nom=row['product_category']
        )
        if created:
            categories_created += 1
        
        # Créer ou récupérer le fournisseur
        supplier, created = Supplier.objects.get_or_create(
            nom=row['supplier'],
            defaults={
                'email': f"{row['supplier'].lower().replace(' ', '_')}@example.com",
                'telephone': '555-0100'
            }
        )
        if created:
            suppliers_created += 1
        
        # Créer ou récupérer le produit
        product, created = Product.objects.get_or_create(
            nom=row['product_name'],
            defaults={
                'code_barre': f"SKU{hash(row['product_name']) % 1000000:06d}",
                'categorie': category,
                'fournisseur': supplier,
                'delai_livraison_jours': int(row['lead_time_days']),
                'niveau_reapprovisionnement': int(row['reorder_level']),
                'saisonnalite': row['seasonality'],
                'prix_unitaire': 0.00,  # Sera mis à jour avec les ventes
                'quantite_stock': 100,  # Stock initial
                'description': f"{row['product_name']} - {row['product_category']}"
            }
        )
        if created:
            products_created += 1
    
    print(f"✓ {categories_created} catégories créées")
    print(f"✓ {suppliers_created} fournisseurs créés")
    print(f"✓ {products_created} produits créés")
    print(f"Total: {df.shape[0]} enregistrements traités\n")

def import_sales_data():
    """Importe les données de ventes"""
    print("Importation des ventes...")
    
    df = pd.read_csv('data/supermarket_sales_usa.csv')
    
    # Convertir la colonne date
    df['date'] = pd.to_datetime(df['date'])
    
    ventes_created = 0
    ventes_updated = 0
    
    for _, row in df.iterrows():
        # Récupérer le produit
        try:
            product = Product.objects.get(nom=row['product_name'])
            
            # Mettre à jour le prix du produit si nécessaire
            if product.prix_unitaire == 0:
                product.prix_unitaire = float(row['unit_price'])
                product.prix_achat = float(row['cost_price'])
                product.save()
                ventes_updated += 1
            
            # Récupérer la ville
            city = City.objects.get(nom=row['city'])
            
            # Créer la vente
            vente, created = Vente.objects.get_or_create(
                numero_commande=str(row['order_id']),
                defaults={
                    'date': row['date'],
                    'produit': product,
                    'ville': city,
                    'quantite': int(row['units_sold']),
                    'prix_unitaire': float(row['unit_price']),
                    'montant_total': float(row['total_sales']),
                    'prix_achat': float(row['cost_price']),
                    'profit': float(row['profit']),
                    'segment_client': row['customer_segment'],
                    'promotion': row['promotion'] == 'Yes',
                    'taille_magasin': row['store_size']
                }
            )
            if created:
                ventes_created += 1
                
        except Product.DoesNotExist:
            print(f"⚠ Produit non trouvé: {row['product_name']}")
        except City.DoesNotExist:
            print(f"⚠ Ville non trouvée: {row['city']}")
        except Exception as e:
            print(f"⚠ Erreur lors de l'import de la vente {row['order_id']}: {str(e)}")
    
    print(f"✓ {ventes_created} ventes créées")
    print(f"✓ {ventes_updated} produits mis à jour avec les prix")
    print(f"Total: {df.shape[0]} enregistrements traités\n")

def main():
    """Fonction principale d'import"""
    print("=" * 60)
    print("IMPORTATION DES DONNÉES CSV AVEC PANDAS")
    print("=" * 60 + "\n")
    
    try:
        # Import dans l'ordre
        import_regions_demographics()
        import_products_info()
        import_sales_data()
        
        print("=" * 60)
        print("✓ IMPORTATION TERMINÉE AVEC SUCCÈS!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
