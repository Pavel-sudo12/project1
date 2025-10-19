from django.contrib import admin
from django import forms
from .models import Product, ProductImage

class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'
        widgets = {
            'product_type': forms.Select(choices=Product.PRODUCT_TYPE_CHOICES),  # Dropdown с русскими названиями
            'price': forms.NumberInput(attrs={'min': 0}),
        }

    def clean_product_type(self):
        data = self.cleaned_data['product_type']
        if not data:
            raise forms.ValidationError('Тип продукта обязателен.')
        return data


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image_path',)
    max_num = 5
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('product')

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        return super().formfield_for_manytomany(db_field, request, **kwargs)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        existing_count = self.model.objects.filter(product=form.instance).count()
        new_count = len([inst for inst in instances if not inst.pk])  # Новые
        if existing_count + new_count > 5:
            raise forms.ValidationError('Можно добавить не больше 5 изображений на продукт.')
        for instance in instances:
            if not instance.pk:
                instance.save()
        formset.save_m2m()

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    inlines = [ProductImageInline]
    list_display = ('name_ru', 'product_type', 'price', 'get_images_count')
    list_filter = ('product_type', 'price')
    search_fields = ('name_ru', 'name_uz', 'description_ru')
    readonly_fields = ('id',)

    def get_images_count(self, obj):
        """Отображает количество изображений в списке"""
        return obj.images.count()
    get_images_count.short_description = 'Количество фото'

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'image_path')
    list_filter = ('product__product_type',)
    search_fields = ('product__name_ru',)