from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Q
from django.contrib import messages
from .models import KnowledgeArticle, Bookmark


@login_required
def article_list(request):
    articles = KnowledgeArticle.objects.filter(is_published=True)
    query = request.GET.get('q')
    category = request.GET.get('category')
    if query:
        articles = articles.filter(Q(title__icontains=query) | Q(content__icontains=query))
    if category:
        articles = articles.filter(category=category)
    return render(request, 'knowledge/list.html', {'articles': articles})


@login_required
def article_detail(request, pk):
    article = get_object_or_404(KnowledgeArticle, pk=pk)
    bookmarked = Bookmark.objects.filter(employee=request.user, article=article).exists()
    return render(request, 'knowledge/detail.html', {'article': article, 'bookmarked': bookmarked})


@login_required
def toggle_bookmark(request, pk):
    article = get_object_or_404(KnowledgeArticle, pk=pk)
    bookmark = Bookmark.objects.filter(employee=request.user, article=article)
    if bookmark.exists():
        bookmark.delete()
        messages.info(request, 'Bookmark removed.')
    else:
        Bookmark.objects.create(employee=request.user, article=article)
        messages.success(request, 'Resource bookmarked.')
    return redirect('article_detail', pk=pk)
