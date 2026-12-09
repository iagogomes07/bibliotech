from functools import wraps
from django.core.exceptions import PermissionDenied

def pode_administrar(usuario):
    return usuario.is_authenticated and (usuario.is_superuser or usuario.perfil == 'ADMINISTRADOR')

def pode_gerenciar(usuario):
    return usuario.is_authenticated and (usuario.is_superuser or usuario.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO'])

def restrito(teste):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not teste(request.user):
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapper
    return decorator

administrador_required = restrito(pode_administrar)
gerenciamento_required = restrito(pode_gerenciar)
