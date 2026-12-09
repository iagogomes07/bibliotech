from rest_framework.permissions import BasePermission, SAFE_METHODS

from .permissions import pode_gerenciar


class ConsultaOuGerenciamento(BasePermission):

    message = 'Você não possui permissão para realizar esta operação.'

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if request.method in SAFE_METHODS:
            return True

        return pode_gerenciar(request.user)


class ApenasGerenciamento(BasePermission):

    message = 'Acesso restrito aos administradores e bibliotecários.'

    def has_permission(self, request, view):

        return pode_gerenciar(request.user)