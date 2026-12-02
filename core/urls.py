from django.contrib import admin
from django.shortcuts import redirect
from django.urls import include, path

from bugs.views import dashboard, login_view, logout_view, register

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', login_view, name='login'),
    path('register/', register, name='register'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard, name='dashboard'),
    path('bugs/', include('bugs.urls')),
    path('', lambda request: redirect('dashboard')),
]
