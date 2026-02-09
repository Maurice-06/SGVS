# ventes/models.py
from django.db import models
from django.contrib.auth.models import User
from stock.models import Product
from geographie.models import RegionDemographics

class Sale(models.Model):
    """Représente une seule transaction complète."""
    order_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    cashier = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Caissier")
    region_demographics = models.ForeignKey(RegionDemographics, on_delete=models.SET_NULL, null=True, blank=True)
    customer_segment = models.CharField(max_length=50, default='Standard')
    promotion = models.BooleanField(default=False)
    store_size = models.CharField(max_length=50, default='Medium')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Montant Total")
    total_profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Date et Heure")
    
    def __str__(self):
        return f"Vente #{self.order_id or self.id} par {self.cashier.username if self.cashier else 'N/A'}"

class SaleItem(models.Model):
    """Détaille les produits vendus dans une transaction (ligne de vente)."""
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items', verbose_name="Vente")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Produit")
    quantity = models.IntegerField(verbose_name="Quantité Vendue")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix Unitaire")
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name} dans Vente #{self.sale.id}"
    
    class Meta:
        verbose_name = "Article de Vente"
        verbose_name_plural = "Articles de Vente"
