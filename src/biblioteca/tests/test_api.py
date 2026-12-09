from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from biblioteca.models import (
    Usuario,
    Categoria,
    Livro,
    Leitor,
    Emprestimo,
)


class APIRestTest(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.admin = Usuario.objects.create_user(
            username="admin_teste",
            email="admin@exemplo.com",
            perfil="ADMINISTRADOR"
        )

        cls.bibliotecario = Usuario.objects.create_user(
            username="bibliotecario_teste",
            email="bibliotecario@exemplo.com",
            perfil="BIBLIOTECARIO"
        )

        cls.leitor_usuario = Usuario.objects.create_user(
            username="leitor_teste",
            email="leitor@exemplo.com",
            perfil="LEITOR"
        )

        cls.categoria = Categoria.objects.create(
            nome="Tecnologia"
        )

        cls.livro = Livro.objects.create(
            titulo="Clean Code",
            autor="Robert C. Martin",
            isbn="9780132350884",
            editora="Pearson",
            ano_publicacao=2009,
            categoria=cls.categoria,
            quantidade=2
        )

        cls.leitor = Leitor.objects.create(
            nome="Leitor Teste",
            cpf="52998224725",
            email="cadastro@exemplo.com",
            telefone="61999999999"
        )

    def test_api_sem_autenticacao(self):

        resposta = self.client.get("/api/v1/livros/")

        self.assertEqual(resposta.status_code, 403)

    def test_listar_livros(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.get("/api/v1/livros/")

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["count"], 1)

    def test_consultar_livro(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.get(
            f"/api/v1/livros/{self.livro.pk}/"
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["titulo"], "Clean Code")

    def test_buscar_livro(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.get(
            "/api/v1/livros/?search=Clean"
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["count"], 1)

    def test_cadastrar_categoria(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.post(
            "/api/v1/categorias/",
            {
                "nome": "Ficção",
                "descricao": "Livros fictícios"
            },
            format="json"
        )

        self.assertEqual(resposta.status_code, 201)
        self.assertTrue(
            Categoria.objects.filter(nome="Ficção").exists()
        )

    def test_editar_livro(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.patch(
            f"/api/v1/livros/{self.livro.pk}/",
            {"quantidade": 5},
            format="json"
        )

        self.assertEqual(resposta.status_code, 200)

        self.livro.refresh_from_db()

        self.assertEqual(self.livro.quantidade, 5)

    def test_excluir_livro(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.delete(
            f"/api/v1/livros/{self.livro.pk}/"
        )

        self.assertEqual(resposta.status_code, 204)
        self.assertFalse(
            Livro.objects.filter(pk=self.livro.pk).exists()
        )

    def test_quantidade_invalida(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.patch(
            f"/api/v1/livros/{self.livro.pk}/",
            {"quantidade": 0},
            format="json"
        )

        self.assertEqual(resposta.status_code, 400)

    def test_leitor_consulta_livros(self):

        self.client.force_authenticate(user=self.leitor_usuario)

        resposta = self.client.get("/api/v1/livros/")

        self.assertEqual(resposta.status_code, 200)

    def test_leitor_nao_cadastra_categoria(self):

        self.client.force_authenticate(user=self.leitor_usuario)

        resposta = self.client.post(
            "/api/v1/categorias/",
            {"nome": "Teste"},
            format="json"
        )

        self.assertEqual(resposta.status_code, 403)

    def test_leitor_nao_acessa_dados_pessoais(self):

        self.client.force_authenticate(user=self.leitor_usuario)

        resposta = self.client.get("/api/v1/leitores/")

        self.assertEqual(resposta.status_code, 403)

    def test_leitor_nao_acessa_emprestimos(self):

        self.client.force_authenticate(user=self.leitor_usuario)

        resposta = self.client.get("/api/v1/emprestimos/")

        self.assertEqual(resposta.status_code, 403)

    def test_bibliotecario_cadastra_categoria(self):

        self.client.force_authenticate(user=self.bibliotecario)

        resposta = self.client.post(
            "/api/v1/categorias/",
            {
                "nome": "História",
                "descricao": "Livros históricos"
            },
            format="json"
        )

        self.assertEqual(resposta.status_code, 201)

    def test_criar_emprestimo(self):

        self.client.force_authenticate(user=self.admin)

        resposta = self.client.post(
            "/api/v1/emprestimos/",
            {
                "livro": self.livro.pk,
                "leitor": self.leitor.pk,
                "data_prevista_devolucao": (
                    timezone.localdate() + timedelta(days=7)
                ).isoformat()
            },
            format="json"
        )

        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(Emprestimo.objects.count(), 1)

    def test_devolver_emprestimo(self):

        self.client.force_authenticate(user=self.admin)

        emprestimo = Emprestimo.objects.create(
            livro=self.livro,
            leitor=self.leitor,
            data_prevista_devolucao=(
                timezone.localdate() + timedelta(days=7)
            ),
            status="ATIVO"
        )

        resposta = self.client.post(
            f"/api/v1/emprestimos/{emprestimo.pk}/devolver/"
        )

        self.assertEqual(resposta.status_code, 200)

        emprestimo.refresh_from_db()

        self.assertEqual(emprestimo.status, "DEVOLVIDO")
        self.assertIsNotNone(emprestimo.data_devolucao)