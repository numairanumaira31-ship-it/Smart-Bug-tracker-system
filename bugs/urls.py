from django.urls import path

from . import views

urlpatterns = [
    path('', views.bug_list, name='bug_list'),
    path('dashboard/', views.dashboard, name='dashboard_app'),
    path('<int:bug_id>/', views.bug_detail, name='bug_detail'),
    path('update/<int:bug_id>/<str:status>/', views.update_bug_status, name='update_bug_status'),
    path('delete/<int:bug_id>/', views.delete_bug, name='delete_bug'),
    path('register/', views.register_view, name='bug_register'),
]
