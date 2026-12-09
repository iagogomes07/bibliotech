from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from django.core.exceptions import ValidationError

from biblioteca.models import (
    Categoria,
    Livro,
    Leitor,
    Emprestimo,
)


class LivroModelTest(TestCase):

    def setUp(self):

        self.categoria = Categoria.objects.create(
            nome="Tecnologia",
            descricao="Livros de tecnologia"
        )

        self.livro = Livro.objects.create(
            titulo="Clean Code",
            autor="Robert C. Martin",
            isbn="9780132350884",
            editora="Pearson",
            ano_publicacao=2009,
            categoria=self.categoria,
            quantidade=2
        )

        self.leitor = Leitor.objects.create(
            nome="Leitor Teste",
            cpf="52998224725",
            email="leitor@exemplo.com",
            telefone="61999999999"
        )

    def criar_emprestimo(self):

        return Emprestimo.objects.create(
            livro=self.livro,
            leitor=self.leitor,
            data_prevista_devolucao=(
                timezone.localdate() + timedelta(days=7)
            ),
            status="ATIVO"
        )

    def test_cadastro_livro(self):

        self.assertEqual(self.livro.titulo, "Clean Code")
        self.assertEqual(self.livro.quantidade, 2)

    def test_disponibilidade_inicial(self):

        self.assertEqual(self.livro.quantidade_disponivel, 2)
        self.assertTrue(self.livro.disponivel)

    def test_disponibilidade_apos_emprestimo(self):

        self.criar_emprestimo()

        self.assertEqual(self.livro.quantidade_emprestada, 1)
        self.assertEqual(self.livro.quantidade_disponivel, 1)

    def test_livro_sem_exemplares_disponiveis(self):

        self.criar_emprestimo()
        self.criar_emprestimo()

        self.assertEqual(self.livro.quantidade_disponivel, 0)
        self.assertFalse(self.livro.disponivel)

    def test_impedir_emprestimo_sem_estoque(self):

        self.criar_emprestimo()
        self.criar_emprestimo()

        emprestimo = Emprestimo(
            livro=self.livro,
            leitor=self.leitor,
            data_prevista_devolucao=(
                timezone.localdate() + timedelta(days=7)
            ),
            status="ATIVO"
        )

        with self.assertRaises(ValidationError):
            emprestimo.full_clean()

    def test_devolucao_restaura_disponibilidade(self):

        emprestimo = self.criar_emprestimo()

        emprestimo.status = "DEVOLVIDO"
        emprestimo.save()

        self.assertEqual(self.livro.quantidade_disponivel, 2)
        self.assertIsNotNone(emprestimo.data_devolucao)

    def test_data_devolucao_invalida(self):

        emprestimo = Emprestimo(
            livro=self.livro,
            leitor=self.leitor,
            data_prevista_devolucao=(
                timezone.localdate() - timedelta(days=1)
            ),
            status="ATIVO"
        )

        with self.assertRaises(ValidationError):
            emprestimo.full_clean()

    def test_atualizacao_de_emprestimo_atrasado(self):

        emprestimo = self.criar_emprestimo()

        Emprestimo.objects.filter(pk=emprestimo.pk).update(
            data_prevista_devolucao=(
                timezone.localdate() - timedelta(days=1)
            )
        )

        Emprestimo.atualizar_atrasados()

        emprestimo.refresh_from_db()

        self.assertEqual(emprestimo.status, "ATRASADO")