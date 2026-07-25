from django.urls import path, include
from django.contrib import admin
from core import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('admin/', admin.site.urls),
    path('api/', include('core.urls')),
]
