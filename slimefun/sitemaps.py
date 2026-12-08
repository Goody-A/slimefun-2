from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Item


class ItemSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Item.objects.filter(page=True, is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('item_detail', kwargs={'slug': obj.slug})