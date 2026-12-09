from django.test import TestCase

from biblioteca.forms import (
    LivroForm,
    CategoriaForm,
    LeitorForm,
)

from biblioteca.models import Categoria


class LeitorFormTest(TestCase):

    def setUp(self):
        self.dados = {
            "nome": "Leitor Teste",
            "cpf": "52998224725",
            "email": "leitor@exemplo.com",
            "telefone": "61999999999",
        }

    def test_leitor_valido(self):
        form = LeitorForm(data=self.dados)
        self.assertTrue(form.is_valid(), form.errors)

    def test_cpf_curto(self):
        self.dados["cpf"] = "123"
        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("cpf", form.errors)

    def test_cpf_com_letras(self):
        self.dados["cpf"] = "ABCDEFGHIJK"
        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("cpf", form.errors)

    def test_cpf_repetido(self):
        self.dados["cpf"] = "11111111111"
        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("cpf", form.errors)

    def test_cpf_digito_invalido(self):
        self.dados["cpf"] = "52998224726"
        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("cpf", form.errors)

    def test_telefone_curto(self):
        self.dados["telefone"] = "123"
        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("telefone", form.errors)

    def test_telefone_com_letras(self):
        self.dados["telefone"] = "ABCDEFGHIJK"
        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("telefone", form.errors)

    def test_email_invalido(self):
        self.dados["email"] = "emailinvalido"
        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_cpf_duplicado(self):
        LeitorForm(data=self.dados).save()

        self.dados["email"] = "outro@exemplo.com"

        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("cpf", form.errors)

    def test_email_duplicado(self):
        LeitorForm(data=self.dados).save()

        self.dados["cpf"] = "12345678909"

        form = LeitorForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)


class CategoriaFormTest(TestCase):

    def test_categoria_valida(self):
        form = CategoriaForm(data={
            "nome": "Tecnologia",
            "descricao": "Livros de tecnologia",
        })

        self.assertTrue(form.is_valid(), form.errors)

    def test_categoria_duplicada(self):
        Categoria.objects.create(nome="Tecnologia")

        form = CategoriaForm(data={
            "nome": "Tecnologia",
            "descricao": "Categoria duplicada",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("nome", form.errors)

    def test_categoria_sem_nome(self):
        form = CategoriaForm(data={
            "nome": "",
            "descricao": "Categoria sem nome",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("nome", form.errors)


class LivroFormTest(TestCase):

    def setUp(self):
        self.categoria = Categoria.objects.create(
            nome="Tecnologia"
        )

        self.dados = {
            "titulo": "Clean Code",
            "autor": "Robert C. Martin",
            "isbn": "9780132350884",
            "editora": "Pearson",
            "ano_publicacao": 2009,
            "categoria": self.categoria.pk,
            "quantidade": 3,
        }

    def test_livro_valido(self):
        form = LivroForm(data=self.dados)
        self.assertTrue(form.is_valid(), form.errors)

    def test_quantidade_zero(self):
        self.dados["quantidade"] = 0
        form = LivroForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("quantidade", form.errors)

    def test_quantidade_negativa(self):
        self.dados["quantidade"] = -1
        form = LivroForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("quantidade", form.errors)

    def test_isbn_duplicado(self):
        LivroForm(data=self.dados).save()

        form = LivroForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("isbn", form.errors)

    def test_livro_sem_titulo(self):
        self.dados["titulo"] = ""
        form = LivroForm(data=self.dados)

        self.assertFalse(form.is_valid())
        self.assertIn("titulo", form.errors)