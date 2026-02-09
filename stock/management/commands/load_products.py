import pandas as pd
from django.core.management.base import BaseCommand
from django.conf import settings
from stock.models import Category, Supplier, Product
from decimal import Decimal

class Command(BaseCommand):
    help = "Importe les produits depuis data/products_info.csv et data/supermarket_sales_usa.csv"

    def handle(self, *args, **options):
        base_dir = settings.BASE_DIR
        path_products = base_dir / 'data' / 'products_info.csv'
        path_sales = base_dir / 'data' / 'supermarket_sales_usa.csv'

        if not path_products.exists():
            self.stderr.write(self.style.ERROR(f"Fichier introuvable: {path_products}"))
            return
        if not path_sales.exists():
            self.stderr.write(self.style.ERROR(f"Fichier introuvable: {path_sales}"))
            return

        # 1. Importer les produits de base depuis products_info.csv
        self.stdout.write("Étape 1: Importation des produits de base (products_info.csv)...")
        try:
            df_products = pd.read_csv(path_products)
            # Normaliser les noms de colonnes (espaces, etc.)
            df_products.columns = df_products.columns.str.strip()

            for _, row in df_products.iterrows():
                cat_name = str(row.get('product_category', '')).strip()
                product_name = str(row.get('product_name', '')).strip()
                if not product_name:
                    continue
                category, _ = Category.objects.get_or_create(name=cat_name)
                supplier_name = str(row.get('supplier', '')).strip() or f"Fournisseur {cat_name}"
                supplier, _ = Supplier.objects.get_or_create(
                    name=supplier_name,
                    defaults={'contact_person': 'Contact'}
                )
                Product.objects.get_or_create(
                    name=product_name,
                    defaults={
                        'category': category,
                        'supplier': supplier,
                        'unit_price': Decimal('9.99'),
                        'cost_price': Decimal('0'),
                        'stock_quantity': int(row.get('reorder_level', 50)),
                        'lead_time_days': int(row.get('lead_time_days', 7)),
                        'reorder_level': int(row.get('reorder_level', 10)),
                        'seasonality': str(row.get('seasonality', 'Medium')).strip()[:20] or 'Medium',
                    }
                )
            self.stdout.write(self.style.SUCCESS(f"  {len(df_products)} produits de base traités."))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Erreur produits de base: {e}"))
            import traceback
            traceback.print_exc()

        # 2. Enrichir / ajouter les produits depuis supermarket_sales_usa.csv (prix, stock initial)
        self.stdout.write("Étape 2: Enrichissement depuis supermarket_sales_usa.csv...")
        try:
            df_sales = pd.read_csv(path_sales)
            df_sales.columns = df_sales.columns.str.strip()

            # Produits uniques avec premier prix / coût trouvé
            unique = df_sales.groupby(['product_category', 'product_name']).agg({
                'unit_price': 'first',
                'cost_price': 'first',
            }).reset_index()

            created_count = 0
            updated_count = 0
            for _, row in unique.iterrows():
                product_name = str(row['product_name']).strip()
                category_name = str(row['product_category']).strip()
                if not product_name:
                    continue
                unit_price = Decimal(str(row.get('unit_price', 9.99)))
                cost_price = Decimal(str(row.get('cost_price', 0)))

                category, _ = Category.objects.get_or_create(name=category_name)
                supplier_name = f"Fournisseur {category_name}"
                supplier, _ = Supplier.objects.get_or_create(
                    name=supplier_name,
                    defaults={'contact_person': 'Gestionnaire'}
                )

                product, created = Product.objects.get_or_create(
                    name=product_name,
                    defaults={
                        'category': category,
                        'supplier': supplier,
                        'unit_price': unit_price,
                        'cost_price': cost_price,
                        'stock_quantity': 50,
                        'lead_time_days': 7,
                        'reorder_level': 10,
                        'seasonality': 'Medium',
                    }
                )
                if created:
                    created_count += 1
                else:
                    # Mettre à jour les prix si on les avait par défaut
                    if product.unit_price == Decimal('9.99') or product.cost_price == Decimal('0'):
                        product.unit_price = unit_price
                        product.cost_price = cost_price
                        product.save(update_fields=['unit_price', 'cost_price'])
                        updated_count += 1

            self.stdout.write(self.style.SUCCESS(f"  {created_count} produits créés, {updated_count} mis à jour depuis les ventes."))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Erreur ventes: {e}"))
            import traceback
            traceback.print_exc()

        total = Product.objects.count()
        self.stdout.write(self.style.SUCCESS(f"\nTOTAL: {total} produits dans la base."))
