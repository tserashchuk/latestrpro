import json

from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views import View
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse, Http404
from recycle.models import *
from recycle import catalog_structure as catalog
from bitrix24 import *
#from bx24_orm import *

from django.db.models import FloatField
from django.db.models.functions import Cast


def _unit_label(color):
    return 'шт' if color == 'Штук' else 'кг'


def _format_price(raw):
    try:
        value = float(str(raw).replace(',', '.').replace(' ', ''))
    except (TypeError, ValueError):
        return raw or '—'
    return f'{value:,.2f}'.replace(',', ' ').replace('.', ',')


def product_row(product):
    image = ''
    if product.product_image and str(product.product_image) not in ('placeholder.jpg',):
        try:
            image = product.product_image.url
        except ValueError:
            image = ''
    return {
        'name': product.product_name,
        'price': _format_price(product.product_price),
        'unit': _unit_label(product.color),
        'category': product.category.cat_name,
        'category_url': product.category.get_absolute_url(),
        'url': product.get_absolute_url(),
        'image': image,
    }


def _catalog_queryset():
    return Product.objects.select_related('category').only(
        'product_name', 'product_slug', 'product_price', 'color', 'product_image',
        'category__cat_name', 'category__cat_slug',
    )


def catalog_products(page):
    """Resolve products for a structure page from DB categories and optional name filters."""
    products = _catalog_queryset()
    if page.get('kind') != 'price':
        slugs = []
        if page.get('category_slug'):
            slugs.append(page['category_slug'])
        slugs.extend(page.get('extra_slugs') or ())
        if slugs:
            products = products.filter(category__cat_slug__in=slugs)
        elif page.get('product_query') is None and not page.get('fallback_all'):
            products = products.none()
        query = page.get('product_query')
        if query is not None:
            filtered = products.filter(query)
            if not page.get('fallback_all') or filtered.exists():
                products = filtered
    rows = []
    for product in products.order_by('category_id', 'product_name'):
        if not product.product_price:
            continue
        rows.append(product_row(product))
    return rows


def catalog_price_groups(products):
    groups = []
    current = None
    for row in products:
        if not current or current['name'] != row['category']:
            current = {'name': row['category'], 'url': row['category_url'], 'products': []}
            groups.append(current)
        current['products'].append(row)
    return groups


def catalog_sections(page):
    slug = page.get('category_slug')
    if not slug or not page.get('sections'):
        return []
    base = _catalog_queryset().filter(category__cat_slug=slug)
    result = []
    for section in page['sections']:
        items = []
        for product in base.filter(section['query']).order_by('product_name'):
            if not product.product_price:
                continue
            items.append(product_row(product))
        if items:
            result.append({'title': section['title'], 'products': items})
    return result


def site_nav_context():
    return {
        'catalog_menu': catalog.menu_pages(),
        'catalog_hubs': [
            catalog.get_page(path) for path in (
                'skupka-radiodetaley', 'skupka-plat', 'kondensatory',
                'mikroshemy', 'tranzistory', 'lampy', 'ceny',
            ) if catalog.get_page(path)
        ],
    }

class Home(View):
    # City centres for the Russian demo, not street coordinates or the legacy points.
    trips = [
        ('14.12.26', [
            ('Москва', 55.756, 37.617), ('Зеленоград', 55.983, 37.185),
            ('Домодедово', 55.437, 37.768), ('Видное', 55.551, 37.706),
            ('Серпухов', 54.915, 37.416), ('Чехов', 55.149, 37.477),
        ]),
        ('15.12.26', [
            ('Тверь', 56.859, 35.917), ('Ярославль', 57.626, 39.884),
            ('Владимир', 56.129, 40.407), ('Иваново', 56.999, 40.973),
            ('Рязань', 54.629, 39.736), ('Калуга', 54.513, 36.262),
            ('Тула', 54.193, 37.617),
        ]),
        ('16.12.26', [
            ('Подольск', 55.431, 37.545), ('Химки', 55.889, 37.446),
            ('Мытищи', 55.911, 37.737), ('Королёв', 55.916, 37.855),
            ('Балашиха', 55.797, 37.938), ('Люберцы', 55.677, 37.893),
            ('Одинцово', 55.679, 37.263),
        ]),
        ('11.12.26', [
            ('Санкт-Петербург', 59.939, 30.316), ('Всеволожск', 60.02, 30.645),
            ('Гатчина', 59.565, 30.129), ('Выборг', 60.71, 28.749),
            ('Тихвин', 59.645, 33.542),
        ]),
    ]

    def get_context(self):
        categories = list(Category.objects.order_by('id'))
        by_slug = {category.cat_slug: category for category in categories}
        featured_map = (
            ('plata', 'skupka-plat'),
            ('mikroshema', 'mikroshemy'),
            ('kondensator', 'kondensatory'),
            ('tranzistor', 'tranzistory'),
            ('rezistor', 'rezistory'),
        )
        featured = []
        for slug, path in featured_map:
            category = by_slug.get(slug)
            page = catalog.get_page(path)
            if category and page:
                featured.append({
                    'name': category.cat_name,
                    'slug': category.cat_slug,
                    'url': catalog.page_url(path),
                    'image': f'img/{category.cat_slug}.webp',
                })
        context = {
            'categories': categories,
            'featured': featured,
            'articles': Article.objects.order_by('-pub_date')[:3],
            'locations': [
                {'city': city, 'coords': [lat, lon], 'date': date, 'office': city == 'Москва'}
                for date, cities in self.trips for city, lat, lon in cities
            ],
            'is_home': True,
        }
        context.update(site_nav_context())
        return context

    def get(self, request):
        return render(request, 'index.html', self.get_context())

    def post(self, request):
        try:
            products12 = request.POST['ppp']
            phone = request.POST['PHONE']
            name = request.POST['NAME']
            bx24 = Bitrix24('https://rpro.bitrix24.by/rest/92/saku8kz7khsln7as/')
            bx24.callMethod('crm.lead.add',
                            fields={
                                "TITLE": name,
                                "NAME": name or 'Заявка с калькулятора',
                                "STATUS_ID": "NEW",
                                "OPENED": "Y",
                                "ASSIGNED_BY_ID": 76,
                                "PHONE": [{"VALUE": phone, "VALUE_TYPE": "WORK"}],
                                "UF_CRM_1614585863220": products12
                            },
                            )
        except Exception as e:
            print(e)

        return render(request, 'index.html', self.get_context())


class ArticleView(View):
    def get(self, request, article_slug):
        article = Article.objects.get(article_slug=article_slug)
        return render(request, 'article.html', {'article': article})
        
class Opt(View):
    def get(self, request):
        return render(request, 'opt.html')

class Review(View):
    def get(self, request, tone):
        punkt = Punkt.objects.get(id=request.GET.get('id'))
        if tone == 'positive':
            punkt.punkt_positive = punkt.punkt_positive + 1
            punkt.save()
        if tone == 'negative':
            punkt.punkt_negative = punkt.punkt_negative + 1
            punkt.save()

        return render(request, 'review.html',{'tone':tone, 'punkt':punkt})

class CategoryView(View):
    def get(self, request):
        return redirect(catalog.page_url('skupka-radiodetaley'), permanent=True)


class Products(View):
    def get(self, request, cat_slug):
        path = catalog.CATEGORY_PATHS.get(cat_slug)
        if path:
            return redirect(catalog.page_url(path), permanent=True)
        category = get_object_or_404(Category, cat_slug=cat_slug)
        products = Product.objects.annotate(price_as_float=Cast('product_price', output_field=FloatField())).filter(category=category).order_by('-price_as_float')
        if products and products[0].color == 'Штук':
            alter_title = f'За 10 деталей {products[0].product_desc} артикула вы получите {products[0].price_as_float * 10} ₽'
            flag = products[0].price_as_float * 10
        elif products:
            alter_title = f'За 100 грамм {products[0].product_desc} артикула вы получите {round(products[0].price_as_float / 10, 4)} ₽'
            flag = products[0].price_as_float / 10
        else:
            alter_title, flag = '', 0
        return render(request, 'products.html', {'category': category, 'promo_product': alter_title, 'flag': flag})


class CatalogPage(View):
    def get(self, request, catalog_path=''):
        path = catalog.normalize_path(catalog_path or request.path)
        page = catalog.get_page(path)
        if not page:
            raise Http404
        products = catalog_products(page)
        context = {
            'page': page,
            'breadcrumbs': catalog.breadcrumbs(path),
            'children': catalog.child_pages(path),
            'products': products,
            'price_groups': catalog_price_groups(products) if page.get('kind') == 'price' else [],
            'sections': catalog_sections(page),
            'hero_scatter': catalog.hero_scatter_for(page),
            'is_home': False,
        }
        context.update(site_nav_context())
        return render(request, 'catalog/page.html', context)


class SkupkaRedirect(View):
    def get(self, request):
        return redirect(catalog.page_url('skupka-radiodetaley'), permanent=True)


class CatalizatorRedirect(View):
    def get(self, request):
        return redirect(catalog.page_url('katalizatory'), permanent=True)


class Singleproduct(View):
    def get(self, request, product_slug):
        product = get_object_or_404(Product.objects.select_related('category'), product_slug=product_slug)
        row = product_row(product)
        related = (
            _catalog_queryset().filter(category_id=product.category_id, product_price__isnull=False)
            .exclude(pk=product.pk).exclude(product_price='').order_by('product_name')[:12]
        )
        title = product.product_title or product.product_name
        for junk in ('РесайклПро', 'RPRO', 'rpro.by', 'Беларуси', 'Минске', 'BYN'):
            title = title.replace(junk, '')
        title = ' '.join(title.replace('|', ' ').split()) or product.product_name
        context = {
            'product': product,
            'product_photo': row['image'],
            'hero_scatter': [] if row['image'] else catalog.hero_scatter_for({'category_slug': product.category.cat_slug}),
            'page_title_text': f'{title} — ЭкоСкуп',
            'price_display': row['price'],
            'unit': row['unit'],
            'related': [product_row(item) for item in related],
            'is_home': False,
        }
        context.update(site_nav_context())
        return render(request, 'product.html', context)


class ProductModalView(View):
    def get(self, request, product_id):
        product = Product.objects.get(id=product_id)
        return render(request, 'product-modal.html', {'product': product})


class Contact(View):
    messageSent = False
    products = Product.objects.all()

    def get(self, request):
        return render(request, 'contact.html', {'products': self.products, 'messageSent':  self.messageSent})

    def post(self, request):
        name = request.POST['name']
        surname = request.POST['surname']
        email = request.POST['email']
        phone = request.POST['phone']
        message = request.POST['message']

        send_mail(
            f"{surname} {name}",
            message,
            email,
            ["dierbekibragimov@gmail.com  "]
        )
        messageSent = True
        return render(request, 'contact.html', {'products': self.products, 'messageSent': messageSent})


class Skupka(SkupkaRedirect):
    pass


class Punkty(View):
    def get(self, request):
        regions = Region.objects.all()
        return render(request, 'punkty.html', {'regions': regions})


class News(View):
    def get(self, request):
        stock = False
        articles = Article.objects.all().order_by("-pub_date")
        paginator = Paginator(articles, 8)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        for article in articles:
            if article.isStock == True:
                stock = True
        return render(request, 'news.html', {'articles': articles, 'stock': stock, 'page_obj': page_obj})


class Bytov(View):
    def get(self, request):
        return render(request, 'priem.html')


class Vyvoz(View):
    def get(self, request):
        return render(request, 'vyvoz.html')


class Yuriki(View):
    def get(self, request):
        return render(request, 'yuriki.html')


class Bezvozmezdno(View):
    def get(self, request):
        return render(request, 'bezvozmezdno.html')


class RegionView(View):
    def get(self, request, region_slug):
        region = Region.objects.get(region_slug=region_slug)
        categorys = Category.objects.all()
        return render(request, 'regionpage.html', {'region': region, 'categorys': categorys})


class Spisanie(View):
    def get(self, request):
        return render(request, 'spisanie.html')


class Job(View):
    def get(self, request):
        return render(request, 'job.html')
        
class Catalizator(CatalizatorRedirect):
    pass

def handle_error404(request, exception):
    return render(request, "404.html", status=404)
# a.bobkov@rpro.by


class Search(View):
    def get(self, request):
        return render(request, 'search.html')

    def post(self, request):
        senddata = {}
        senddataart = {}
        data = json.loads(request.body)
        products = Product.objects.all()
        i = 0
        for product in products:
            if product.product_desc == str(data['searchquery']):
                senddataart[product.id] = [product.product_name, product.product_price, product.color,
                                           product.product_desc]
        for product in products:
            if product.product_desc == str(data['searchquery']):
                continue
            if i > 50:
                break
            if product.product_name.lower().find(str(data['searchquery']).lower()) != -1:
                senddata[product.id] = [product.product_name,
                                        product.product_price, product.color, product.product_desc]
                i += 1
        return HttpResponse(json.dumps([senddata, senddataart]), content_type="application/json")
