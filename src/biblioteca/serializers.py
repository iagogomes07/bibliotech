from copy import copy

from rest_framework import serializers
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Categoria, Livro, Leitor, Emprestimo
from .forms import LeitorForm


class CategoriaSerializer(serializers.ModelSerializer):

    class Meta:
        model = Categoria
        fields = ['id', 'nome', 'descricao']


class LivroSerializer(serializers.ModelSerializer):

    categoria_nome = serializers.CharField(
        source='categoria.nome',
        read_only=True
    )

    quantidade_emprestada = serializers.IntegerField(
        read_only=True
    )

    quantidade_disponivel = serializers.IntegerField(
        read_only=True
    )

    disponivel = serializers.BooleanField(
        read_only=True
    )

    class Meta:
        model = Livro

        fields = [
            'id',
            'titulo',
            'autor',
            'isbn',
            'editora',
            'ano_publicacao',
            'categoria',
            'categoria_nome',
            'quantidade',
            'quantidade_emprestada',
            'quantidade_disponivel',
            'disponivel',
        ]

    def validate_quantidade(self, quantidade):

        if quantidade < 1:
            raise serializers.ValidationError(
                'A quantidade deve ser de pelo menos 1 exemplar.'
            )

        if self.instance:
            if quantidade < self.instance.quantidade_emprestada:
                raise serializers.ValidationError(
                    'Quantidade inferior ao número de exemplares emprestados.'
                )

        return quantidade


class LeitorSerializer(serializers.ModelSerializer):

    email = serializers.EmailField()

    class Meta:
        model = Leitor

        fields = [
            'id',
            'nome',
            'cpf',
            'email',
            'telefone',
            'data_cadastro',
        ]

        read_only_fields = ['data_cadastro']

    def validate(self, attrs):

        dados = {}

        for campo in ['nome', 'cpf', 'email', 'telefone']:

            if campo in attrs:
                dados[campo] = attrs[campo]

            elif self.instance:
                dados[campo] = getattr(self.instance, campo)

        form = LeitorForm(
            data=dados,
            instance=copy(self.instance) if self.instance is not None else None
        )

        if not form.is_valid():
            raise serializers.ValidationError({
                campo: list(erros)
                for campo, erros in form.errors.items()
            })

        return {campo: form.cleaned_data[campo] for campo in attrs}


class EmprestimoSerializer(serializers.ModelSerializer):

    livro_titulo = serializers.CharField(
        source='livro.titulo',
        read_only=True
    )

    leitor_nome = serializers.CharField(
        source='leitor.nome',
        read_only=True
    )

    status = serializers.SerializerMethodField()

    class Meta:
        model = Emprestimo

        fields = [
            'id',
            'livro',
            'livro_titulo',
            'leitor',
            'leitor_nome',
            'data_emprestimo',
            'data_prevista_devolucao',
            'data_devolucao',
            'status',
        ]

        read_only_fields = [
            'data_emprestimo',
            'data_devolucao',
            'status',
        ]

    def get_status(self, obj) -> str:

        if obj.status == 'DEVOLVIDO':
            return 'DEVOLVIDO'

        if obj.data_prevista_devolucao < timezone.localdate():
            return 'ATRASADO'

        return 'ATIVO'

    def validate_data_prevista_devolucao(self, data):

        if data < timezone.localdate():
            raise serializers.ValidationError(
                'A data não pode estar no passado.'
            )

        return data

    def create(self, validated_data):

        try:

            with transaction.atomic():

                livro = Livro.objects.select_for_update().get(
                    pk=validated_data['livro'].pk
                )

                validated_data['livro'] = livro

                emprestimo = Emprestimo(
                    **validated_data,
                    status='ATIVO'
                )

                emprestimo.full_clean()
                emprestimo.save()

                return emprestimo

        except ValidationError as erro:

            raise serializers.ValidationError(
                erro.message_dict
                if hasattr(erro, 'message_dict')
                else erro.messages
            )