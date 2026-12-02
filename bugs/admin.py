from django.contrib import admin

from .models import Bug, Comment


@admin.register(Bug)
class BugAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'priority', 'reported_by', 'assigned_to', 'created_at')
    list_filter = ('status', 'priority', 'reported_by', 'assigned_to')
    search_fields = ('title', 'description', 'reported_by__username')
    ordering = ('-created_at',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('bug', 'user', 'created_at')
    list_filter = ('created_at', 'user')
    search_fields = ('comment', 'bug__title')
    ordering = ('-created_at',)

