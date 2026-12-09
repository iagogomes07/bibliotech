from rest_framework import viewsets, filters, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from django.db.models.deletion import ProtectedError
from django.utils import timezone

from .models import Categoria, Livro, Leitor, Emprestimo

from .serializers import (
    CategoriaSerializer,
    LivroSerializer,
    LeitorSerializer,
    EmprestimoSerializer,
)

from .api_permissions import (
    ConsultaOuGerenciamento,
    ApenasGerenciamento,
)


class ExclusaoProtegidaMixin:

    def perform_destroy(self, instance):
        try:
            instance.delete()

        except ProtectedError:
            raise ValidationError({
                'erro': 'Este registro possui vínculos e não pode ser excluído.'
            })


class CategoriaViewSet(
    ExclusaoProtegidaMixin,
    viewsets.ModelViewSet
):
    queryset = Categoria.objects.order_by('nome')
    serializer_class = CategoriaSerializer
    permission_classes = [ConsultaOuGerenciamento]

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = ['nome', 'descricao']
    ordering_fields = ['nome', 'id']

    def perform_destroy(self, instance):

        if Livro.objects.filter(categoria=instance).exists():
            raise ValidationError({
                'erro': 'Esta categoria possui livros vinculados.'
            })

        super().perform_destroy(instance)


class LivroViewSet(
    ExclusaoProtegidaMixin,
    viewsets.ModelViewSet
):
    queryset = Livro.objects.select_related(
        'categoria'
    ).order_by('titulo')

    serializer_class = LivroSerializer
    permission_classes = [ConsultaOuGerenciamento]

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        'titulo',
        'autor',
        'isbn',
        'categoria__nome',
    ]

    ordering_fields = [
        'titulo',
        'autor',
        'ano_publicacao',
        'quantidade',
    ]


class LeitorViewSet(
    ExclusaoProtegidaMixin,
    viewsets.ModelViewSet
):
    queryset = Leitor.objects.order_by('nome')
    serializer_class = LeitorSerializer
    permission_classes = [ApenasGerenciamento]

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = ['nome', 'cpf', 'email']
    ordering_fields = ['nome', 'data_cadastro']


class EmprestimoViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet
):
    queryset = Emprestimo.objects.select_related(
        'livro', 'leitor'
    ).order_by('-data_emprestimo', '-id')

    serializer_class = EmprestimoSerializer
    permission_classes = [ApenasGerenciamento]

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        'livro__titulo',
        'leitor__nome',
    ]

    ordering_fields = [
        'data_emprestimo',
        'data_prevista_devolucao',
    ]

    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):

        emprestimo = self.get_object()

        alterados = Emprestimo.objects.filter(
            pk=emprestimo.pk,
            status__in=['ATIVO', 'ATRASADO']
        ).update(
            status='DEVOLVIDO',
            data_devolucao=timezone.localdate()
        )

        if not alterados:
            return Response(
                {'erro': 'Este empréstimo já foi devolvido.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        emprestimo.refresh_from_db()

        return Response(
            self.get_serializer(emprestimo).data,
            status=status.HTTP_200_OK
        )