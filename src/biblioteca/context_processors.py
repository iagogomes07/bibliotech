from .permissions import pode_administrar, pode_gerenciar

def permissoes_usuario(request):
    return {'pode_administrar': pode_administrar(request.user), 'pode_gerenciar': pode_gerenciar(request.user)}
