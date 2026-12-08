from django import forms
from .models import Livro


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

        return quantidade