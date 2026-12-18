from django.shortcuts import render,get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q ,Count
from .utils import extract_toc_from_html
from .models import Blog , Tags ,ItemsUsed
from django.http import JsonResponse

def blog_list(request):
    blogs = Blog.objects.filter(is_published=True).select_related('author')

    q = request.GET.get('q')
    if q :
        blogs = blogs.filter(title__icontains=q)

    tag_slug = request.GET.get('tag')
    if tag_slug :
        blogs = blogs.filter(tags__slug=tag_slug)

    paginator = Paginator(blogs,6)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'blogs':page_obj,
        'tags' : Tags.objects.filter(main=True),
        'active_tag':tag_slug,
        'q':q,
    }
    return render(request,'blog/blog_list.html',context)

def blog_api(request):
    blogs = Blog.objects.filter(
        is_published=True
    ).select_related('author')

    q = request.GET.get('q')
    if q:
        blogs = blogs.filter(title__icontains=q)

    tag_slug = request.GET.get('tag')
    if tag_slug:
        blogs = blogs.filter(tags__slug=tag_slug)

    paginator = Paginator(blogs, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    return JsonResponse({
        'blogs': [
            {
                'id': blog.id,
                'title': blog.title,
                'excerpt': blog.excerpt or '',
                'cover': blog.cover.url if blog.cover else '',
                'slug': blog.slug,
                'author': blog.author.username,
                'created_at': blog.created_at.strftime('%Y-%m-%d'),
            }
            for blog in page_obj
        ],
        'has_next': page_obj.has_next(),
        'has_previous': page_obj.has_previous(),
        'next_page': page_obj.next_page_number() if page_obj.has_next() else None,
        'previous_page': page_obj.previous_page_number() if page_obj.has_previous() else None,
        'current_page': page_obj.number,
        'num_pages': paginator.num_pages,
        'page_range': list(paginator.page_range),
    })

def blog_detail(request,slug):
    blog = get_object_or_404(Blog.objects.select_related('author'),slug=slug)
    tags = blog.tags.all()
    items= ItemsUsed.objects.filter(blog=blog).select_related('item').order_by('-order')
    body_html ,toc_items = extract_toc_from_html(blog.body)
    related_blogs = Blog.objects.filter(
        is_published = True
    ).exclude(id=blog.id).select_related('author').annotate(
        common_tags=Count('tags',filter=Q(tags__in=blog.tags.all()),distinct=True)
        ).order_by('-common_tags')[:3]
    context={
        'blog':blog,
        'body_html': body_html,
        'tags':tags,
        'items':items,
        'toc_items':toc_items,
        'related_blogs':related_blogs,
    }
    return render(request,'blog/blog_detail.html',context)