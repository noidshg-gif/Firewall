from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('gjirafa-products/', views.gjirafa_products, name='gjirafa_products'),
    path('search/', views.search_all_stores, name='search_all_stores'),
]

