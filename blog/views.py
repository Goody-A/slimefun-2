from django.shortcuts import render,get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q ,Count
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.db import DatabaseError
from .utils import extract_toc_from_html
from .models import Blog , Tags ,ItemsUsed ,Comment , BlockedIP
from .forms import CommentForm
from datetime import timedelta
from django.utils import timezone
from django.contrib.admin.views.decorators import staff_member_required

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
    comments = blog.comments.filter(
        is_public=True, reply__isnull=True
    ).prefetch_related('parent_comment').order_by('-created_at')
    comments_paginator = Paginator(comments, 5)
    comments_page = comments_paginator.get_page(request.GET.get('cpage'))
    context={
        'blog':blog,
        'body_html': body_html,
        'tags':tags,
        'items':items,
        'comments': comments_page,
        'toc_items':toc_items,
        'related_blogs':related_blogs,
        'comments_total': comments.count(),
        'commnet_enabled':settings.COMMENTS_ENABLED,
    }
    return render(request,'blog/blog_detail.html',context)


@require_POST
@csrf_protect
def create_comment(request):
    if not settings.COMMENTS_ENABLED:
        return JsonResponse({
            'success': False,
            'message': 'ارسال دیدگاه موقتاً غیرفعال است.'
        }, status=503)

    ip = request.META.get('HTTP_X_REAL_IP')
    if BlockedIP.is_blocked(ip):
        return JsonResponse({
            'success': False,
            'message': 'شما از ارسال دیدگاه مسدود شده‌اید.'
        }, status=403)
    
    blog_id = request.POST.get('blog_id')

    if not blog_id or not blog_id.isdigit():
        return JsonResponse({
            'success': False,
            'message': 'شناسه پست نامعتبر است.'
        }, status=400)

    blog = get_object_or_404(Blog, id=blog_id, is_published=True)
    form = CommentForm(request.POST)

    if not form.is_valid():
        return JsonResponse({
            'success': False,
            'errors': form.errors
        }, status=400)


    recent_comment = Comment.objects.filter(
        ip_address=ip,
        created_at__gte=timezone.now() - timedelta(minutes=5)
    ).exists()

    if recent_comment:
        return JsonResponse({
            'success': False,
            'message': 'هر ۵ دقیقه فقط یک دیدگاه می‌توانید ارسال کنید.'
        }, status=429)

    try:
        comment = form.save(commit=False)
        comment.blog = blog
        comment.is_public = False
        comment.ip_address = ip
        comment.save()

    except DatabaseError:
        return JsonResponse({
            'success': False,
            'message': 'خطا در ذخیره نظر. دوباره تلاش کنید.'
        }, status=500)

    return JsonResponse({
        'success': True,
        'message': 'نظر شما با موفقیت ثبت شد و پس از تأیید منتشر می‌شود.'
    }, status=201)


@require_POST
@csrf_protect
@staff_member_required
def create_reply(request):
    blog_id = request.POST.get('blog_id')
    parent_id = request.POST.get('parent_id')
    body = (request.POST.get('body') or '').strip()

    if not blog_id or not blog_id.isdigit():
        return JsonResponse({'success': False, 'message': 'شناسه پست نامعتبر است.'}, status=400)
    if not parent_id or not parent_id.isdigit():
        return JsonResponse({'success': False, 'message': 'شناسه کامنت والد نامعتبر است.'}, status=400)
    if len(body) < 2:
        return JsonResponse({'success': False, 'message': 'متن پاسخ خیلی کوتاه است.'}, status=400)

    blog = get_object_or_404(Blog, id=blog_id, is_published=True)
    parent = get_object_or_404(Comment, id=parent_id, blog=blog, is_public=True, reply__isnull=True)

    try:
        reply = Comment.objects.create(
            blog=blog,
            name=request.user.get_full_name() or request.user.username,
            body=body,
            reply=parent,
            reply_at=timezone.now(),
            is_public=True, 
            ip_address=request.META.get('REMOTE_ADDR'),
        )
    except DatabaseError:
        return JsonResponse({'success': False, 'message': 'خطا در ذخیره پاسخ.'}, status=500)

    return JsonResponse({
        'success': True,
        'message': 'پاسخ با موفقیت ثبت و منتشر شد.',
        'reply': {
            'id': reply.id,
            'name': reply.name,
            'body': reply.body,
            'created_at': reply.reply_at.strftime('%Y-%m-%d'),
        }
    }, status=201)

@staff_member_required
def comment_manage(request):
    status = request.GET.get('status', 'pending')
    q = request.GET.get('q', '').strip()
    blog_id = request.GET.get('blog')

    base = Comment.objects.filter(reply__isnull=True)

    stats = base.aggregate(
        total=Count('id'),
        public=Count('id', filter=Q(is_public=True)),
        pending=Count('id', filter=Q(is_public=False)),
    )

    comments = (
        Comment.objects
        .select_related('blog', 'reply')
        .prefetch_related('parent_comment')  
        .order_by('-created_at')
    )

    if status == 'pending':
        comments = comments.filter(is_public=False, reply__isnull=True)
    elif status == 'public':
        comments = comments.filter(is_public=True, reply__isnull=True)

    if q:
        comments = comments.filter(
            Q(name__icontains=q) | Q(body__icontains=q) | Q(blog__title__icontains=q)
        )

    if blog_id and blog_id.isdigit():
        comments = comments.filter(blog_id=blog_id)

    paginator = Paginator(comments, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'comments': page_obj,
        'status': status,
        'q': q,
        'blogs': Blog.objects.all().only('id', 'title'),
        'selected_blog': blog_id,
        'blocked_ips': BlockedIP.objects.filter(is_active=True)[:50],
        'pending_count': stats['pending'],
        'total_count': stats['total'],
        'public_count': stats['public'],
    }
    return render(request, 'blog/comment_manage.html', context)


@staff_member_required
@require_POST
def comment_approve(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    comment.is_public = True
    comment.save(update_fields=['is_public'])
    return JsonResponse({'success': True, 'message': 'کامنت تایید شد.'})


@staff_member_required
@require_POST
def comment_reject(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    comment.is_public = False
    comment.save(update_fields=['is_public'])
    return JsonResponse({'success': True, 'message': 'کامنت رد شد.'})


@staff_member_required
@require_POST
def comment_delete(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    comment.delete()
    return JsonResponse({'success': True, 'message': 'کامنت حذف شد.'})


@staff_member_required
@require_POST
def comment_reply(request, comment_id):
    """پاسخ ادمین به کامنت"""
    parent = get_object_or_404(Comment, id=comment_id, is_public=True, reply__isnull=True)
    body = (request.POST.get('body') or '').strip()
    if len(body) < 2:
        return JsonResponse({'success': False, 'message': 'متن پاسخ خیلی کوتاه است.'}, status=400)

    reply = Comment.objects.create(
        blog=parent.blog,
        name=request.user.get_full_name() or request.user.username,
        body=body,
        reply=parent,
        reply_at=timezone.now(),
        is_public=True,
        ip_address=request.META.get('REMOTE_ADDR'),
    )
    return JsonResponse({
        'success': True,
        'message': 'پاسخ ثبت شد.',
        'reply': {
            'id': reply.id,
            'name': reply.name,
            'body': reply.body,
            'created_at': reply.reply_at.strftime('%Y-%m-%d'),
        }
    })


@staff_member_required
@require_POST
def block_ip(request):
    ip = (request.POST.get('ip') or '').strip()
    reason = (request.POST.get('reason') or '').strip()
    days = request.POST.get('days')

    if not ip:
        return JsonResponse({'success': False, 'message': 'IP نامعتبر است.'}, status=400)

    expires_at = None
    if days and days.isdigit() and int(days) > 0:
        expires_at = timezone.now() + timedelta(days=int(days))

    obj, created = BlockedIP.objects.update_or_create(
        ip_address=ip,
        defaults={
            'reason': reason,
            'expires_at': expires_at,
            'is_active': True,
        }
    )
    return JsonResponse({
        'success': True,
        'message': 'IP با موفقیت مسدود شد.' if created else 'IP به‌روزرسانی شد.'
    })


@staff_member_required
@require_POST
def unblock_ip(request):
    ip = (request.POST.get('ip') or '').strip()
    if not ip:
        return JsonResponse({'success': False, 'message': 'IP نامعتبر است.'}, status=400)
    updated = BlockedIP.objects.filter(ip_address=ip, is_active=True).update(is_active=False)
    if not updated:
        return JsonResponse({'success': False, 'message': 'IP پیدا نشد.'}, status=404)
    return JsonResponse({'success': True, 'message': 'IP از بلاک خارج شد.'})