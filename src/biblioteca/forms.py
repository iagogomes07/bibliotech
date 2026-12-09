from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Livro, Categoria, Leitor, Emprestimo, Usuario


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = [
            'titulo',
            'autor',
            'isbn',
            'editora',
            'ano_publicacao',
            'categoria',
            'quantidade',
        ]

        labels = {
            'titulo': 'Título',
            'autor': 'Autor',
            'isbn': 'ISBN',
            'editora': 'Editora',
            'ano_publicacao': 'Ano de publicação',
            'categoria': 'Categoria',
            'quantidade': 'Quantidade de exemplares',
        }

    def clean_quantidade(self):
        quantidade = self.cleaned_data['quantidade']

        if quantidade < 1:
            raise forms.ValidationError(
                'A quantidade deve ser de pelo menos 1 exemplar.'
            )

        if self.instance.pk:
            if quantidade < self.instance.quantidade_emprestada:
                raise forms.ValidationError(
                    'A quantidade não pode ser menor que o número de exemplares emprestados.'
                )

        return quantidade


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nome', 'descricao']

        labels = {
            'nome': 'Nome da categoria',
            'descricao': 'Descrição',
        }

        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 4}),
        }


class LeitorForm(forms.ModelForm):
    email = forms.EmailField(label='E-mail')

    class Meta:
        model = Leitor
        fields = [
            'nome',
            'cpf',
            'email',
            'telefone',
        ]

        labels = {
            'nome': 'Nome completo',
            'cpf': 'CPF',
            'email': 'E-mail',
            'telefone': 'Telefone',
        }

        widgets = {
            'cpf': forms.TextInput(attrs={
                'maxlength': 11,
                'placeholder': 'Somente números',
                'inputmode': 'numeric',
            }),

            'telefone': forms.TextInput(attrs={
                'maxlength': 11,
                'placeholder': 'DDD + telefone',
                'inputmode': 'numeric',
            }),
        }

    def clean_cpf(self):
        cpf = self.cleaned_data['cpf'].strip()

        if (
            len(cpf) != 11
            or not cpf.isascii()
            or not cpf.isdigit()
        ):
            raise forms.ValidationError(
                'O CPF deve conter exatamente 11 números.'
            )

        if cpf == cpf[0] * 11:
            raise forms.ValidationError(
                'CPF inválido.'
            )

        for i in range(9, 11):
            soma = sum(
                int(cpf[j]) * (i + 1 - j)
                for j in range(i)
            )

            digito = (soma * 10) % 11

            if digito == 10:
                digito = 0

            if digito != int(cpf[i]):
                raise forms.ValidationError(
                    'CPF inválido.'
                )

        return cpf

    def clean_telefone(self):
        telefone = self.cleaned_data['telefone'].strip()

        if (
            not telefone.isascii()
            or not telefone.isdigit()
            or len(telefone) not in (10, 11)
        ):
            raise forms.ValidationError(
                'O telefone deve conter 10 ou 11 números, incluindo o DDD.'
            )

        return telefone


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = [
            'livro',
            'leitor',
            'data_prevista_devolucao',
        ]

        widgets = {
            'data_prevista_devolucao': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        ids = [
            livro.pk
            for livro in Livro.objects.all()
            if livro.disponivel
        ]

        self.fields['livro'].queryset = (
            Livro.objects.filter(pk__in=ids)
        )

        self.fields[
            'data_prevista_devolucao'
        ].widget.attrs['min'] = timezone.localdate().isoformat()

    def clean_data_prevista_devolucao(self):
        data = self.cleaned_data['data_prevista_devolucao']

        if data < timezone.localdate():
            raise forms.ValidationError(
                'A data não pode estar no passado.'
            )

        return data


class UsuarioForm(UserCreationForm):
    class Meta:
        model = Usuario
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'perfil',
        ]


class UsuarioEdicaoForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'perfil',
            'is_active',
        ]