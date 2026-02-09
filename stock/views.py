from django.shortcuts import render
from .models import Product, Category, Supplier

def product_list(request):
    products = Product.objects.all()
    return render(request, 'stock/product_list.html', {'products': products})

def category_list(request):
    categories = Category.objects.all()
    return render(request, 'stock/category_list.html', {'categories': categories})

def supplier_list(request):
    suppliers = Supplier.objects.all()
    return render(request, 'stock/supplier_list.html', {'suppliers': suppliers})
