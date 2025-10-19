# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models

class Product(models.Model):
    name_ru = models.TextField(blank=True, null=True)
    name_uz = models.TextField(blank=True, null=True)
    description_ru = models.TextField(blank=True, null=True)
    description_uz = models.TextField(blank=True, null=True)
    price = models.IntegerField(blank=True, null=True)

    PRODUCT_TYPE_CHOICES = [
        ('bedroom', 'Спальня'),
        ('kitchen', 'Кухня'),
        ('living_room', 'Гостиная'),
        ('hallway', 'Прихожая'),
        ('wardrobe', 'Шкафы'),
    ]
    product_type = models.CharField(max_length=50, choices=PRODUCT_TYPE_CHOICES, null=False)

    class Meta:
        db_table = 'product_cart'

    def __str__(self):
        return self.name_ru or 'Unnamed Product'

class ProductImage(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, db_column='product_id', related_name='images')
    image_path = models.ImageField(upload_to='product_images/', max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'product_image'

    def __str__(self):
        return f"Image for {self.product.name_ru if self.product else 'Unknown'}"
