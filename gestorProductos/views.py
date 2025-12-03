from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from .models import Libro, Autor

# Función auxiliar para verificar si es administrador
def es_administrador(user):
    return user.is_staff

# ============================================
# VISTAS DE LIBROS
# ============================================

@login_required
def libro_list(request):
    """Lista de libros según el rol del usuario"""
    user = request.user
    
    if user.is_staff:
        # Administrador ve todos los libros
        libros = Libro.objects.all()
    else:
        # Usuario normal solo ve sus libros
        libros = Libro.objects.filter(creado_por=user)
    
    # Búsqueda
    search = request.GET.get('search', '')
    if search:
        libros = libros.filter(
            Q(nombre__icontains=search) |
            Q(autor__nombre__icontains=search) |
            Q(autor__apellidos__icontains=search) |
            Q(isbn__icontains=search)
        )
    
    context = {
        'libros': libros,
        'search': search,
        'es_admin': user.is_staff
    }
    return render(request, 'gestorProductos/libro_list.html', context)


@login_required
def libro_detail(request, pk):
    """Detalle de un libro"""
    libro = get_object_or_404(Libro, pk=pk)
    
    # Usuario normal solo puede ver sus propios libros
    if not request.user.is_staff and libro.creado_por != request.user:
        messages.error(request, 'No tienes permiso para ver este libro.')
        return redirect('gestorProductos:libro_list')
    
    context = {
        'libro': libro,
        'es_admin': request.user.is_staff
    }
    return render(request, 'gestorProductos/libro_detail.html', context)


@login_required
def libro_create(request):
    """Crear un nuevo libro"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        descripcion = request.POST.get('descripcion')
        precio = request.POST.get('precio')
        autor_id = request.POST.get('autor')
        isbn = request.POST.get('isbn', '')
        stock = request.POST.get('stock', 0)
        
        try:
            autor = Autor.objects.get(pk=autor_id)
            libro = Libro.objects.create(
                nombre=nombre,
                descripcion=descripcion,
                precio=precio,
                autor=autor,
                creado_por=request.user,
                isbn=isbn,
                stock=stock
            )
            messages.success(request, f'Libro "{libro.nombre}" creado exitosamente.')
            return redirect('gestorProductos:libro_detail', pk=libro.pk)
        except Autor.DoesNotExist:
            messages.error(request, 'El autor seleccionado no existe.')
        except Exception as e:
            messages.error(request, f'Error al crear el libro: {str(e)}')
    
    autores = Autor.objects.all()
    context = {
        'autores': autores,
        'accion': 'Crear'
    }
    return render(request, 'gestorProductos/libro_form.html', context)


@login_required
def libro_update(request, pk):
    """Editar un libro existente"""
    libro = get_object_or_404(Libro, pk=pk)
    
    # Usuario normal solo puede editar sus propios libros
    if not request.user.is_staff and libro.creado_por != request.user:
        messages.error(request, 'No tienes permiso para editar este libro.')
        return redirect('gestorProductos:libro_list')
    
    if request.method == 'POST':
        libro.nombre = request.POST.get('nombre')
        libro.descripcion = request.POST.get('descripcion')
        libro.precio = request.POST.get('precio')
        autor_id = request.POST.get('autor')
        libro.isbn = request.POST.get('isbn', '')
        libro.stock = request.POST.get('stock', 0)
        
        try:
            libro.autor = Autor.objects.get(pk=autor_id)
            libro.save()
            messages.success(request, f'Libro "{libro.nombre}" actualizado exitosamente.')
            return redirect('gestorProductos:libro_detail', pk=libro.pk)
        except Autor.DoesNotExist:
            messages.error(request, 'El autor seleccionado no existe.')
        except Exception as e:
            messages.error(request, f'Error al actualizar el libro: {str(e)}')
    
    autores = Autor.objects.all()
    context = {
        'libro': libro,
        'autores': autores,
        'accion': 'Editar'
    }
    return render(request, 'gestorProductos/libro_form.html', context)


@login_required
@user_passes_test(es_administrador)
def libro_delete(request, pk):
    """Eliminar un libro - Solo administradores"""
    libro = get_object_or_404(Libro, pk=pk)
    
    if request.method == 'POST':
        nombre = libro.nombre
        libro.delete()
        messages.success(request, f'Libro "{nombre}" eliminado exitosamente.')
        return redirect('gestorProductos:libro_list')
    
    context = {
        'libro': libro
    }
    return render(request, 'gestorProductos/libro_confirm_delete.html', context)


# ============================================
# VISTAS DE AUTORES (SOLO ADMINISTRADORES)
# ============================================

@login_required
@user_passes_test(es_administrador)
def autor_list(request):
    """Lista de autores - Solo administradores"""
    autores = Autor.objects.all()
    
    # Búsqueda
    search = request.GET.get('search', '')
    if search:
        autores = autores.filter(
            Q(nombre__icontains=search) |
            Q(apellidos__icontains=search)
        )
    
    context = {
        'autores': autores,
        'search': search
    }
    return render(request, 'gestorProductos/autor_list.html', context)


@login_required
@user_passes_test(es_administrador)
def autor_detail(request, pk):
    """Detalle de un autor - Solo administradores"""
    autor = get_object_or_404(Autor, pk=pk)
    libros = autor.libros.all()
    
    context = {
        'autor': autor,
        'libros': libros
    }
    return render(request, 'gestorProductos/autor_detail.html', context)


@login_required
@user_passes_test(es_administrador)
def autor_create(request):
    """Crear un nuevo autor - Solo administradores"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        apellidos = request.POST.get('apellidos')
        descripcion = request.POST.get('descripcion', '')
        
        try:
            autor = Autor.objects.create(
                nombre=nombre,
                apellidos=apellidos,
                descripcion=descripcion
            )
            messages.success(request, f'Autor "{autor}" creado exitosamente.')
            return redirect('gestorProductos:autor_detail', pk=autor.pk)
        except Exception as e:
            messages.error(request, f'Error al crear el autor: {str(e)}')
    
    context = {
        'accion': 'Crear'
    }
    return render(request, 'gestorProductos/autor_form.html', context)


@login_required
@user_passes_test(es_administrador)
def autor_update(request, pk):
    """Editar un autor - Solo administradores"""
    autor = get_object_or_404(Autor, pk=pk)
    
    if request.method == 'POST':
        autor.nombre = request.POST.get('nombre')
        autor.apellidos = request.POST.get('apellidos')
        autor.descripcion = request.POST.get('descripcion', '')
        
        try:
            autor.save()
            messages.success(request, f'Autor "{autor}" actualizado exitosamente.')
            return redirect('gestorProductos:autor_detail', pk=autor.pk)
        except Exception as e:
            messages.error(request, f'Error al actualizar el autor: {str(e)}')
    
    context = {
        'autor': autor,
        'accion': 'Editar'
    }
    return render(request, 'gestorProductos/autor_form.html', context)


@login_required
@user_passes_test(es_administrador)
def autor_delete(request, pk):
    """Eliminar un autor - Solo administradores"""
    autor = get_object_or_404(Autor, pk=pk)
    
    # Verificar si tiene libros asociados
    if autor.libros.exists():
        messages.error(request, f'No se puede eliminar el autor "{autor}" porque tiene libros asociados.')
        return redirect('gestorProductos:autor_detail', pk=pk)
    
    if request.method == 'POST':
        nombre = str(autor)
        autor.delete()
        messages.success(request, f'Autor "{nombre}" eliminado exitosamente.')
        return redirect('gestorProductos:autor_list')
    
    context = {
        'autor': autor
    }
    return render(request, 'gestorProductos/autor_confirm_delete.html', context)