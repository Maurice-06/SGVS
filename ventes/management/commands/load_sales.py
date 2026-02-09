import pandas as pd
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from stock.models import Product
from ventes.models import Sale, SaleItem
from datetime import datetime

class Command(BaseCommand):
    def handle(self, *args, **options):
        print(" Importation de TOUTES les ventes...")
        
        try:
            # Lire le fichier
            df = pd.read_csv('../data/supermarket_sales_usa - Sheet1.csv')
            
            # Si une seule colonne, séparer
            if len(df.columns) == 1:
                cols = df.columns[0].split(',')
                data = []
                for value in df.iloc[:, 0]:
                    values = str(value).split(',')
                    if len(values) == len(cols):
                        data.append(values)
                df = pd.DataFrame(data, columns=cols)
            
            print(f"📊 {len(df)} ventes à importer")
            
            # Créer le caissier
            cashier, _ = User.objects.get_or_create(
                username='caissier_prod',
                defaults={'password': 'password123'}
            )
            
            # Statistiques
            stats = {'success': 0, 'errors': 0, 'missing_products': []}
            
            # Importer chaque vente
            for index, row in df.iterrows():
                try:
                    product_name = row['product_name'].strip()
                    
                    # Chercher le produit
                    try:
                        product = Product.objects.get(name=product_name)
                    except Product.DoesNotExist:
                        # Si produit pas trouvé (normalement ça ne devrait pas arriver)
                        stats['missing_products'].append(product_name)
                        stats['errors'] += 1
                        continue
                    
                    # Créer la vente
                    sale = Sale.objects.create(
                        cashier=cashier,
                        timestamp=datetime.strptime(row['date'], '%Y-%m-%d'),
                        total_amount=float(row['total_sales'])
                    )
                    
                    # Créer l'item
                    SaleItem.objects.create(
                        sale=sale,
                        product=product,
                        quantity=int(row['units_sold']),
                        unit_price=float(row['unit_price'])
                    )
                    
                    stats['success'] += 1
                    
                    # Afficher progression
                    if stats['success'] % 20 == 0:
                        print(f"  → {stats['success']} ventes importées...")
                        
                except Exception as e:
                    stats['errors'] += 1
                    continue
            
            # Résumé
            print("\n" + "="*50)
            print(" RÉSUMÉ IMPORTATION VENTES")
            print("="*50)
            print(f" Ventes importées: {stats['success']}")
            print(f" Erreurs: {stats['errors']}")
            
            if stats['missing_products']:
                print(f"\n  Produits non trouvés ({len(set(stats['missing_products']))} uniques):")
                for prod in list(set(stats['missing_products']))[:10]:  # Afficher les 10 premiers
                    print(f"  - {prod}")
                if len(set(stats['missing_products'])) > 10:
                    print(f"  ... et {len(set(stats['missing_products'])) - 10} autres")
            
            print("="*50)
            
        except Exception as e:
            print(f" Erreur majeure: {e}")
