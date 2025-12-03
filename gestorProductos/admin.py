from django.contrib import admin
from .models import Autor, Libro

@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'apellidos', 'fecha_creacion')
    search_fields = ('nombre', 'apellidos')
    list_filter = ('fecha_creacion',)
    ordering = ('-fecha_creacion',)
    
    fieldsets = (
        ('Información del Autor', {
            'fields': ('nombre', 'apellidos', 'descripcion')
        }),
    )


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'autor', 'precio', 'stock', 'creado_por', 'fecha_creacion')
    search_fields = ('nombre', 'autor__nombre', 'autor__apellidos', 'isbn')
    list_filter = ('autor', 'creado_por', 'fecha_creacion')
    ordering = ('-fecha_creacion',)
    
    fieldsets = (
        ('Información del Libro', {
            'fields': ('nombre', 'descripcion', 'autor', 'precio', 'stock', 'isbn')
        }),
        ('Información de Registro', {
            'fields': ('creado_por',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # Si es un nuevo objeto
            obj.creado_por = request.user
        super().save_model(request, obj, form, change)