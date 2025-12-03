from django.urls import path
from . import views

app_name = 'gestorProductos'

urlpatterns = [
    # URLs de Libros
    path('libros/', views.libro_list, name='libro_list'),
    path('libros/crear/', views.libro_create, name='libro_create'),
    path('libros/<int:pk>/', views.libro_detail, name='libro_detail'),
    path('libros/<int:pk>/editar/', views.libro_update, name='libro_update'),
    path('libros/<int:pk>/eliminar/', views.libro_delete, name='libro_delete'),
    
    # URLs de Autores
    path('autores/', views.autor_list, name='autor_list'),
    path('autores/crear/', views.autor_create, name='autor_create'),
    path('autores/<int:pk>/', views.autor_detail, name='autor_detail'),
    path('autores/<int:pk>/editar/', views.autor_update, name='autor_update'),
    path('autores/<int:pk>/eliminar/', views.autor_delete, name='autor_delete'),
]