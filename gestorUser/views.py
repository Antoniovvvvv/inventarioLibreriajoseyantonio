from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login
from .models import PerfilUsuario
from gestorProductos.models import Libro, Autor

class CustomLoginView(LoginView):
    template_name = 'gestorUser/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return '/users/dashboard/'
    
    def form_invalid(self, form):
        messages.error(self.request, 'Usuario o contraseña incorrectos.')
        return super().form_invalid(form)


def registro(request):
    """Vista para registrar nuevos usuarios"""
    if request.user.is_authenticated:
        return redirect('gestorUser:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        telefono = request.POST.get('telefono', '')
        direccion = request.POST.get('direccion', '')
        
        # Validaciones
        if password1 != password2:
            messages.error(request, 'Las contraseñas no coinciden.')
            return render(request, 'gestorUser/registro.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'El nombre de usuario ya está en uso.')
            return render(request, 'gestorUser/registro.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'El email ya está registrado.')
            return render(request, 'gestorUser/registro.html')
        
        if len(password1) < 6:
            messages.error(request, 'La contraseña debe tener al menos 6 caracteres.')
            return render(request, 'gestorUser/registro.html')
        
        try:
            # Crear usuario
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name
            )
            
            # Crear perfil
            PerfilUsuario.objects.create(
                user=user,
                telefono=telefono,
                direccion=direccion
            )
            
            # Iniciar sesión automáticamente
            login(request, user)
            messages.success(request, f'¡Bienvenido {first_name}! Tu cuenta ha sido creada exitosamente.')
            return redirect('gestorUser:dashboard')
            
        except Exception as e:
            messages.error(request, f'Error al crear la cuenta: {str(e)}')
            return render(request, 'gestorUser/registro.html')
    
    return render(request, 'gestorUser/registro.html')


@login_required
def dashboard(request):
    user = request.user
    
    # Estadísticas
    if user.is_staff:
        # Administrador ve todo
        total_libros = Libro.objects.count()
        total_autores = Autor.objects.count()
        total_usuarios = User.objects.filter(is_staff=False).count()
        mis_libros = Libro.objects.all()[:5]  # Últimos 5 libros
        
        context = {
            'total_libros': total_libros,
            'total_autores': total_autores,
            'total_usuarios': total_usuarios,
            'mis_libros': mis_libros,
            'es_admin': True
        }
        return render(request, 'gestorUser/dashboard_admin.html', context)
    else:
        # Usuario normal solo ve sus libros
        mis_libros = Libro.objects.filter(creado_por=user)
        total_mis_libros = mis_libros.count()
        
        context = {
            'total_mis_libros': total_mis_libros,
            'mis_libros': mis_libros[:5],  # Últimos 5
            'es_admin': False
        }
        return render(request, 'gestorUser/dashboard.html', context)


@login_required
def perfil_usuario(request):
    user = request.user
    
    # Obtener o crear perfil
    perfil, created = PerfilUsuario.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        # Actualizar información del usuario
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()
        
        # Actualizar perfil
        perfil.telefono = request.POST.get('telefono', '')
        perfil.direccion = request.POST.get('direccion', '')
        perfil.save()
        
        messages.success(request, 'Perfil actualizado correctamente.')
        return redirect('gestorUser:perfil')
    
    context = {
        'perfil': perfil
    }
    return render(request, 'gestorUser/perfil.html', context)

from django.contrib.auth import logout as auth_logout

def logout_view(request):
    """Vista personalizada de logout"""
    auth_logout(request)
    messages.success(request, 'Has cerrado sesión exitosamente.')
    return redirect('index')