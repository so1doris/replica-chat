from django.contrib import admin
from .models import Attachment, Feedback, Message, Post


class AttachmentInline(admin.StackedInline):
    model = Attachment
    extra = 0
    readonly_fields = ("name", "file")
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "text", "created_at")
    search_fields = ("text", "author__username")
    list_filter = ("created_at", "author")
    inlines = (AttachmentInline,)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "body")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("email", "created_at", "notified")
    list_filter = ("notified", "created_at")
    search_fields = ("email", "body")
    readonly_fields = ("notified",)


admin.site.site_header = "Реплика · Управление"
admin.site.site_title = "Реплика"
