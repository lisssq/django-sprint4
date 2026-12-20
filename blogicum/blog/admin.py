from django.contrib import admin

from .models import Category, Comment, Location, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "is_published", "created_at")
    list_editable = ("is_published",)
    search_fields = ("title", "description", "slug")
    list_filter = ("is_published", "created_at")
    empty_value_display = "---"


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "is_published", "created_at")
    list_editable = ("is_published",)
    search_fields = ("name",)
    list_filter = ("is_published", "created_at")
    empty_value_display = "---"


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "is_published",
        "pub_date",
        "author",
        "category",
        "location",
    )
    list_editable = ("is_published",)
    search_fields = ("title", "text")
    list_filter = ("category", "location", "is_published")
    raw_id_fields = ("author",)
    empty_value_display = "---"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "text", "author", "post", "created_at")
    list_editable = ("text",)
    search_fields = ("text", "author__username", "post__title")
    list_filter = ("created_at",)
    raw_id_fields = ("author", "post")
    empty_value_display = "---"
