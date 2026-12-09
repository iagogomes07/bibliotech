from django import forms
from .models import Livro, Categoria, Leitor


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