from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.contrib import messages

class CustomLoginView(LoginView):
    template_name = 'usuarios/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user
        # Evaluamos el rol definido en tu modelo de Usuario personalizado
        if hasattr(user, 'rol'):
            if user.rol == 'OPERARIO':
                return redirect('parqueo:panel_operario').url
            elif user.rol == 'ADMIN':
                return '/admin/' # O la ruta de tu panel de administrador personalizado
        return redirect('parqueo:panel_operario').url

class CustomLogoutView(LogoutView):
    next_page = 'usuarios:login'