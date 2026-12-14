from django.contrib.sitemaps import Sitemap
from recycle.models import Category, Article, Region, Product
from recycle import catalog_structure as catalog
from django.shortcuts import reverse

class ProductSitemap(Sitemap):
    changefreq = "weekly"
    priority = "0.8"
    protocol = "https"
    
    def items(self):
        return Product.objects.all().order_by('product_slug')
        
    def lastmod(self, item):
        return item.pub_date

class CategorySitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7
    protocol = "https"

    def items(self):
        return Category.objects.all().order_by('cat_slug')

    def lastmod(self, item):
        return item.pub_date

    def location(self, item):
        path = catalog.CATEGORY_PATHS.get(item.cat_slug)
        if path:
            return catalog.page_url(path)
        return reverse('products', args=[item.cat_slug])


class CatalogSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.8
    protocol = 'https'

    def items(self):
        return sorted(catalog.PAGES)

    def location(self, item):
        return catalog.page_url(item)

    def priority(self, item):
        page = catalog.get_page(item)
        return 0.9 if page and page.get('parent') is None else 0.7


class ServicesSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7
    protocol = "https"
    
    def items(self):
        return ['contact', 'punkty', 'news', 'priem', 'yuriki', 'bezvozm', 'spisanie', 'vyvoz', 'vacancies']

    def location(self, item):
        return reverse(item)

class HomeSitemap(Sitemap):
    changefreq = "weekly"
    priority = 1
    protocol = "https"
    
    def items(self):
        return ['home']

    def location(self, item):
        return reverse(item)
        
    #def lastmod(self, item):
    #    return item.pub_date

class ArticlesSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.2
    protocol = "https"
    
    def items(self):
        return Article.objects.all().order_by('article_slug')

    def lastmod(self, item):
        return item.pub_date

class RegionSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.2
    protocol = "https"
    
    def items(self):
        return Region.objects.all().order_by('region_slug')

    def lastmod(self, item):
        return item.pub_date
