from unicodedata import category

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from collections import defaultdict
from django.utils import translation
from .forms import ProductForm, ProductImageFormSet
from .models import Product



def home(request):
    lang = request.GET.get('lang', request.session.get('lang', 'ru'))
    request.session['lang'] = lang

    translation.activate(lang)

    products = Product.objects.all().prefetch_related('images')
    search = request.GET.get('q', '').strip()
    if search:
        products = products.filter(Q(name_ru__icontains=search) | Q(name_uz__icontains=search))

    category = request.GET.get('category', '')
    if category:
        products = products.filter(product_type=category)

    grouped_products = defaultdict(list)
    for product in products:
        grouped_products[product.product_type].append(product)

    translated_products = []
    for p in products:
        translated_products.append({
            'id': p.id,
            'name': p.name_ru if lang == 'ru' else p.name_uz,
            'description': p.description_ru if lang == 'ru' else p.description_uz,
            'price': p.price,
            'product_type': p.product_type,
            'first_image_url': p.images.first().image_path.url if p.images.first() else None,
        })

    # Translated категории
    translated_categories = []
    uz_categories = {'bedroom': "Yotoq xonasi", 'kitchen': "Oshxona", 'living_room': "Mehmonxona", 'hallway': "Koridor",
                     'wardrobe': "Shkaf"}
    for key, value_ru in Product.PRODUCT_TYPE_CHOICES:
        value_uz = uz_categories.get(key, value_ru)
        translated_categories.append((key, value_ru if lang == 'ru' else value_uz))

    context = {
        'products': translated_products,
        'categories': translated_categories,
        'current_lang': lang,
        'search_query': search,  # Для input value
        'selected_category': category,  # Для active кнопки
    }
    return render(request, 'index.html', context)



@login_required  # Только для авторизованных (суперюзер)
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        formset = ProductImageFormSet(request.POST, request.FILES, instance=form.instance if form.instance.pk else None)
        if form.is_valid() and formset.is_valid():
            product = form.save()  # Сохранить продукт
            formset.instance = product  # Связать formset с продуктом
            images = formset.save(commit=False)
            for image in images:
                if image.image_path:  # Если файл выбран
                    image.product = product
                    image.save()  # Сохранить изображение (path в media/product_images/)
            messages.success(request, 'Продукт добавлен успешно!')
            return redirect('home')
        else:
            messages.error(request, 'Ошибки в форме. Проверьте поля.')
    else:
        form = ProductForm()
        formset = ProductImageFormSet()
    return render(request, 'add_product.html', {'form': form, 'formset': formset})
# Create your views here.
