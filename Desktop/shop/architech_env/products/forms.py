from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Product, ProductImage

# Форма для продукта (ModelForm с dropdown и базовыми полями)
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name_ru', 'name_uz', 'description_ru', 'description_uz', 'price', 'product_type']  # Все поля кроме id
        widgets = {
            'product_type': forms.Select(choices=Product.PRODUCT_TYPE_CHOICES),  # Dropdown с 'Спальня' и т.д.
            'price': forms.NumberInput(attrs={'min': 0, 'step': '1000'}),  # Только положительные, шаг 1000 сум
            'description_ru': forms.Textarea(attrs={'rows': 3}),
            'description_uz': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'name_ru': 'Название (RU)',
            'name_uz': 'Название (UZ)',
            'description_ru': 'Описание (RU)',
            'description_uz': 'Описание (UZ)',
            'price': 'Цена (сум)',
            'product_type': 'Тип продукта',
        }

    def clean_price(self):
        price = self.cleaned_data['price']
        if price < 0:
            raise forms.ValidationError('Цена не может быть отрицательной.')
        return price

# Inline-форма для изображений (multiple files)
class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image_path']
        widgets = {
            'image_path': forms.FileInput(attrs={'accept': 'image/*'}),  # Multiple выбор файлов
        }

# Formset для 1–5 изображений (автоматическая обработка multiple)
ProductImageFormSet = forms.inlineformset_factory(
    Product, ProductImage, form=ProductImageForm, extra=1, max_num=5, can_delete=True
)