from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET ,require_http_methods
from django.contrib.admin.views.decorators import staff_member_required 
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.db.models import Q
from .models import Category, Item, ItemEnchantment, CraftingRecipe ,RecipeIngredient
from blog.models import Blog , Comment
import json


def index(request):
    item_count = Item.objects.filter(Q(recipes__isnull=False) |(Q(description__isnull=False) & ~Q(description='')) or 0
).distinct().count()
    categories = Category.objects.filter(parent__isnull=True)
    category_count = categories.count()
    crafting_recipe_count = CraftingRecipe.objects.count()
    latest_blogs = (
        Blog.objects.filter(is_published=True)
        .select_related('author')
        .prefetch_related('tags')
        .order_by('-created_at')[:4]
    )
    comments = Comment.objects.filter(is_public=False).count()
    context = {
        'categories': categories,
        'category_count': category_count,
        'crafting_recipe_count': crafting_recipe_count,
        'latest_blogs': latest_blogs,
        'item_count':item_count,
        'comments':comments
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
                "page": item.page,  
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
                "page": item.page,  
                "energy": item.energy or "",
                "buffer": item.buffer or "",
                "capacity": item.capacity or "",
                "is_electric": item.is_electric,
            }
            for item in items
        ]
    })


def item_detail(request, slug):
    item = get_object_or_404(Item, slug=slug,is_published=True,page=True)
    enchantments = ItemEnchantment.objects.filter(item=item).select_related('enchantment')
    recipes = (
        CraftingRecipe.objects.filter(result_item=item).select_related('station').prefetch_related('ingredients__item').order_by('id'))
    context = {
        'item': item,
        'enchantments': enchantments,
        'recipes': recipes,
    }
    return render(request, 'slimefun/item_detail.html', context)


#------------------------------------------------------------------------------

@staff_member_required
def recipe_builder(request):
    """Main visual page for creating/editing crafting recipes."""
    return render(request, 'slimefun/recipe_builder.html')


@staff_member_required
@require_GET
def recipe_builder_search_items(request):
    """Search items for the recipe builder (returns icon + names)."""
    q = request.GET.get('q', '').strip()
    limit = min(int(request.GET.get('limit', 40)), 80)

    qs = Item.objects.all().order_by('name')
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(persian_name__icontains=q))

    items = qs[:limit]
    return JsonResponse({
        "items": [
            {
                "id": item.id,
                "name": item.name,
                "persian_name": item.persian_name or "",
                "slug": item.slug,
                "icon_url": item.icon.url if item.icon else None,
            }
            for item in items
        ]
    })


@staff_member_required
@require_GET
def recipe_builder_get_recipe(request):
    """Load an existing recipe by id or by result_item id."""
    recipe_id = request.GET.get('recipe_id')
    result_item_id = request.GET.get('result_item_id')

    recipe = None
    if recipe_id:
        recipe = get_object_or_404(
            CraftingRecipe.objects.select_related('result_item', 'station')
            .prefetch_related('ingredients__item'),
            pk=recipe_id
        )
    elif result_item_id:
        recipe = (
            CraftingRecipe.objects
            .filter(result_item_id=result_item_id)
            .select_related('result_item', 'station')
            .prefetch_related('ingredients__item')
            .order_by('id')
            .first()
        )

    if not recipe:
        return JsonResponse({"recipe": None})

    return JsonResponse({
        "recipe": {
            "id": recipe.id,
            "name": recipe.name or "",
            "result_item": {
                "id": recipe.result_item.id,
                "name": recipe.result_item.name,
                "persian_name": recipe.result_item.persian_name or "",
                "icon_url": recipe.result_item.icon.url if recipe.result_item.icon else None,
            },
            "station": {
                "id": recipe.station.id,
                "name": recipe.station.name,
                "persian_name": recipe.station.persian_name or "",
                "icon_url": recipe.station.icon.url if recipe.station.icon else None,
            } if recipe.station else None,
            "result_count": recipe.result_count,
            "rows": recipe.rows,
            "columns": recipe.columns,
            "ingredients": [
                {
                    "slot": ing.slot,
                    "count": ing.count,
                    "item": {
                        "id": ing.item.id,
                        "name": ing.item.name,
                        "persian_name": ing.item.persian_name or "",
                        "icon_url": ing.item.icon.url if ing.item.icon else None,
                    }
                }
                for ing in recipe.ingredients.all()
            ]
        }
    })


@staff_member_required
@require_http_methods(["POST"])
def recipe_builder_save(request):
    """Create or update a crafting recipe from JSON body."""
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    recipe_id = data.get("recipe_id")
    result_item_id = data.get("result_item_id")
    station_id = data.get("station_id")
    result_count = max(1, int(data.get("result_count", 1)))
    rows = max(1, min(6, int(data.get("rows", 3))))
    columns = max(1, min(6, int(data.get("columns", 3))))
    name = (data.get("name") or "").strip()
    ingredients = data.get("ingredients") or []

    if not result_item_id:
        return JsonResponse({"ok": False, "error": "result_item_id is required"}, status=400)

    result_item = get_object_or_404(Item, pk=result_item_id)
    station = None
    if station_id:
        station = get_object_or_404(Item, pk=station_id)

    # Validate ingredients
    clean_ings = []
    seen_slots = set()
    for ing in ingredients:
        slot = int(ing.get("slot", 0))
        item_id = ing.get("item_id")
        count = max(1, int(ing.get("count", 1)))
        if slot < 1 or slot > rows * columns:
            continue
        if slot in seen_slots:
            continue
        if not item_id:
            continue
        try:
            item = Item.objects.get(pk=item_id)
        except Item.DoesNotExist:
            continue
        seen_slots.add(slot)
        clean_ings.append({"slot": slot, "item": item, "count": count})

    with transaction.atomic():
        if recipe_id:
            recipe = get_object_or_404(CraftingRecipe, pk=recipe_id)
            recipe.result_item = result_item
            recipe.station = station
            recipe.result_count = result_count
            recipe.rows = rows
            recipe.columns = columns
            recipe.name = name
            recipe.save()
            # clear old ingredients
            recipe.ingredients.all().delete()
        else:
            recipe = CraftingRecipe.objects.create(
                result_item=result_item,
                station=station,
                result_count=result_count,
                rows=rows,
                columns=columns,
                name=name,
            )

        for ing in clean_ings:
            RecipeIngredient.objects.create(
                recipe=recipe,
                item=ing["item"],
                slot=ing["slot"],
                count=ing["count"],
            )

    return JsonResponse({
        "ok": True,
        "recipe_id": recipe.id,
        "message": "رسپی با موفقیت ذخیره شد"
    })


@staff_member_required
@require_GET
def recipe_builder_list(request):
    """List recent recipes (for the sidebar of the builder)."""
    recipes = (
        CraftingRecipe.objects
        .select_related('result_item', 'station')
        .order_by('-id')[:50]
    )
    return JsonResponse({
        "recipes": [
            {
                "id": r.id,
                "name": r.name or r.result_item.name,
                "result_item": {
                    "id": r.result_item.id,
                    "name": r.result_item.name,
                    "persian_name": r.result_item.persian_name or "",
                    "icon_url": r.result_item.icon.url if r.result_item.icon else None,
                },
                "rows": r.rows,
                "columns": r.columns,
            }
            for r in recipes
        ]
    })