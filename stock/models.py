from django.db import models

# 1. Category Model
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

# 2. Supplier Model
class Supplier(models.Model):
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    def __str__(self):
        return self.name

# 3. Product Model
class Product(models.Model):
    name = models.CharField(max_length=200, unique=True)
    barcode = models.CharField(max_length=50, blank=True, null=True, unique=True, db_index=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    stock_quantity = models.PositiveIntegerField(default=0)
    lead_time_days = models.IntegerField(default=7)
    reorder_level = models.IntegerField(default=10)
    seasonality = models.CharField(max_length=20, default='Medium')

    def __str__(self):
        return self.name
