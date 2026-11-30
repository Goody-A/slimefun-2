from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET
from django.db.models import Q
from .models import Category, Item, ItemEnchantment, CraftingRecipe
from blog.models import Blog


def index(request):
    item_count = Item.objects.count() or 0
    categories = Category.objects.filter(parent__isnull=True)
    category_count = categories.count()
    crafting_recipe_count = CraftingRecipe.objects.count()
    latest_blogs = (
        Blog.objects.filter(is_published=True)
        .select_related('author')
        .prefetch_related('tags')
        .order_by('-created_at')[:4]
    )

    context = {
        'categories': categories,
        'category_count': category_count,
        'crafting_recipe_count': crafting_recipe_count,
        'latest_blogs': latest_blogs,
        'item_count':item_count
    }
    return render(request, 'slimefun/index.html', context)


@require_GET
def guide_api(request):
    node_type = request.GET.get("type")
    node_id = request.GET.get("id")

    if node_type != "category":
        return JsonResponse({"error": "Invalid node type"}, status=400)

    category = get_object_or_404(Category, pk=node_id)

    children = Category.objects.filter(parent=category)
    if children.exists():
        return JsonResponse({
            "type": "categories",
            "title": category.name,
            "items": [
                {
                    "id": c.id,
                    "name": c.name,
                    "slug": c.slug,
                    "description": c.description,
                    "icon_url": c.icon.url if c.icon else None,
                    "icon": "folder",
                }
                for c in children
            ],
        })

    items = Item.objects.filter(category=category, is_published=True)
    return JsonResponse({
        "type": "items",
        "title": category.name,
        "items": [
            {
                "id": item.id,
                "name": item.name,
                "persian_name": item.persian_name,
                "slug": item.slug,
                "icon_url": item.icon.url if item.icon else None,
                "short_description": item.short_description,
                "description": item.description,
                "energy": item.energy or "",
                "energy": item.energy or "",
                "buffer": item.buffer or "",
                "capacity": item.capacity or "",
                "is_electric": item.is_electric,
                "icon": "inventory_2",
            }
            for item in items
        ],
    })


def search_api(request):
    q = request.GET.get('q', '')
    items = Item.objects.filter(
        Q(name__icontains=q) | Q(persian_name__icontains=q),
        is_published=True,
    )
    return JsonResponse({
        "items": [
            {
                "id": item.id,
                "name": item.name,
                "persian_name": item.persian_name,
                "slug": item.slug,
                "icon_url": item.icon.url if item.icon else None,
                "short_description": item.short_description,
                "description": item.description,
                "energy": item.energy or "",
                "energy": item.energy or "",
                "buffer": item.buffer or "",
                "capacity": item.capacity or "",
                "is_electric": item.is_electric,
            }
            for item in items
        ]
    })


def item_detail(request, slug):
    item = get_object_or_404(Item, slug=slug)
    enchantments = ItemEnchantment.objects.filter(item=item).select_related('enchantment')
    recipes = CraftingRecipe.objects.filter(result_item=item).select_related('ingredient')
    context = {
        'item': item,
        'enchantments': enchantments,
        'recipes': recipes,
    }
    return render(request, 'slimefun/item_detail.html', context)