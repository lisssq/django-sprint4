from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Post

POSTS_PER_PAGE = 10
POST_TEMPLATE = "blog/create.html"
COMMENT_TEMPLATE = "blog/comment.html"


def public_post_filter():
    return Q(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
    )


def post_list():
    return (
        Post.objects.select_related(
            "author",
            "category",
            "location",
        )
        .annotate(comment_count=Count("comments"))
        .order_by("-pub_date", "-pk")
    )


def paginate(request, posts):
    return Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get("page"))


def visible_post(request, post_id):
    visibility = public_post_filter()
    if request.user.is_authenticated:
        visibility |= Q(author=request.user)
    return get_object_or_404(
        Post.objects.select_related("author", "category", "location"),
        visibility,
        pk=post_id,
    )


def index(request):
    posts = post_list().filter(public_post_filter())
    return render(
        request,
        "blog/index.html",
        {
            "page_obj": paginate(request, posts),
        },
    )


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )
    posts = post_list().filter(public_post_filter(), category=category)
    return render(
        request,
        "blog/category.html",
        {
            "category": category,
            "page_obj": paginate(request, posts),
        },
    )


def profile(request, username):
    user = get_object_or_404(get_user_model(), username=username)
    posts = post_list().filter(author=user)
    if request.user != user:
        posts = posts.filter(public_post_filter())
    return render(
        request,
        "blog/profile.html",
        {
            "profile": user,
            "page_obj": paginate(request, posts),
        },
    )


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST if request.method == "POST" else None,
        instance=request.user,
    )
    if form.is_valid():
        user = form.save()
        return redirect("blog:profile", username=user.username)
    return render(request, "blog/user.html", {"form": form})


@login_required
def create_post(request):
    form = PostForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
    )
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect("blog:profile", username=request.user.username)
    return render(request, POST_TEMPLATE, {"form": form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect("blog:post_detail", post_id=post_id)
    form = PostForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=post,
    )
    if form.is_valid():
        form.save()
        return redirect("blog:post_detail", post_id=post_id)
    return render(request, POST_TEMPLATE, {"form": form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect("blog:post_detail", post_id=post_id)
    if request.method == "POST":
        post.delete()
        return redirect("blog:profile", username=request.user.username)
    return render(request, POST_TEMPLATE, {"form": PostForm(instance=post)})


def render_post(request, post, form):
    return render(
        request,
        "blog/detail.html",
        {
            "post": post,
            "form": form,
            "comments": post.comments.select_related("author"),
        },
    )


def post_detail(request, post_id):
    return render_post(request, visible_post(request, post_id), CommentForm())


@login_required
@require_POST
def add_comment(request, post_id):
    post = visible_post(request, post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect("blog:post_detail", post_id=post_id)
    return render_post(request, post, form)


@login_required
def edit_comment(request, post_id, comment_id):
    post = visible_post(request, post_id)
    comment = get_object_or_404(post.comments, pk=comment_id)
    if request.user != comment.author:
        return redirect("blog:post_detail", post_id=post_id)
    form = CommentForm(
        request.POST if request.method == "POST" else None,
        instance=comment,
    )
    if form.is_valid():
        form.save()
        return redirect("blog:post_detail", post_id=post_id)
    return render(
        request,
        COMMENT_TEMPLATE,
        {
            "form": form,
            "comment": comment,
        },
    )


@login_required
def delete_comment(request, post_id, comment_id):
    post = visible_post(request, post_id)
    comment = get_object_or_404(post.comments, pk=comment_id)
    if request.user != comment.author:
        return redirect("blog:post_detail", post_id=post_id)
    if request.method == "POST":
        comment.delete()
        return redirect("blog:post_detail", post_id=post_id)
    return render(request, COMMENT_TEMPLATE, {"comment": comment})
