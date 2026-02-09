# Generated migration - add missing Sale/SaleItem fields

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('geographie', '0001_initial'),
        ('ventes', '0002_sale_saleitem_delete_vente'),
    ]

    operations = [
        migrations.AddField(
            model_name='sale',
            name='order_id',
            field=models.CharField(blank=True, max_length=50, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='sale',
            name='region_demographics',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                to='geographie.regiondemographics',
            ),
        ),
        migrations.AddField(
            model_name='sale',
            name='customer_segment',
            field=models.CharField(default='Standard', max_length=50),
        ),
        migrations.AddField(
            model_name='sale',
            name='promotion',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='sale',
            name='store_size',
            field=models.CharField(default='Medium', max_length=50),
        ),
        migrations.AddField(
            model_name='sale',
            name='total_profit',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10),
        ),
        migrations.AddField(
            model_name='saleitem',
            name='cost_price',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10),
        ),
        migrations.AddField(
            model_name='saleitem',
            name='profit',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10),
        ),
    ]
