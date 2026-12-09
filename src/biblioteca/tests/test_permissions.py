from django.test import TestCase
from django.contrib.auth.models import AnonymousUser

from biblioteca.models import Usuario
from biblioteca.permissions import pode_gerenciar


class PermissoesTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.admin = Usuario.objects.create_user(
            username="admin_teste",
            email="admin@exemplo.com",
            password="SenhaTeste123!",
            perfil="ADMINISTRADOR"
        )

        cls.bibliotecario = Usuario.objects.create_user(
            username="bibliotecario_teste",
            email="bibliotecario@exemplo.com",
            password="SenhaTeste123!",
            perfil="BIBLIOTECARIO"
        )

        cls.leitor = Usuario.objects.create_user(
            username="leitor_teste",
            email="leitor@exemplo.com",
            password="SenhaTeste123!",
            perfil="LEITOR"
        )

    def test_admin_pode_gerenciar(self):
        self.assertTrue(pode_gerenciar(self.admin))

    def test_bibliotecario_pode_gerenciar(self):
        self.assertTrue(pode_gerenciar(self.bibliotecario))

    def test_leitor_nao_pode_gerenciar(self):
        self.assertFalse(pode_gerenciar(self.leitor))

    def test_anonimo_nao_pode_gerenciar(self):
        self.assertFalse(pode_gerenciar(AnonymousUser()))

    def test_admin_acessa_usuarios(self):
        self.client.force_login(self.admin)

        resposta = self.client.get("/usuarios/")

        self.assertEqual(resposta.status_code, 200)

    def test_bibliotecario_nao_acessa_usuarios(self):
        self.client.force_login(self.bibliotecario)

        resposta = self.client.get("/usuarios/")

        self.assertEqual(resposta.status_code, 403)

    def test_leitor_nao_acessa_usuarios(self):
        self.client.force_login(self.leitor)

        resposta = self.client.get("/usuarios/")

        self.assertEqual(resposta.status_code, 403)

    def test_leitor_acessa_catalogo(self):
        self.client.force_login(self.leitor)

        resposta = self.client.get("/livros/")

        self.assertEqual(resposta.status_code, 200)

    def test_leitor_nao_cadastra_livros(self):
        self.client.force_login(self.leitor)

        resposta = self.client.get("/livros/novo/")

        self.assertEqual(resposta.status_code, 403)

    def test_bibliotecario_cadastra_livros(self):
        self.client.force_login(self.bibliotecario)

        resposta = self.client.get("/livros/novo/")

        self.assertEqual(resposta.status_code, 200)

    def test_leitor_nao_acessa_emprestimos(self):
        self.client.force_login(self.leitor)

        resposta = self.client.get("/emprestimos/")

        self.assertEqual(resposta.status_code, 403)

    def test_leitor_nao_acessa_dados_pessoais(self):
        self.client.force_login(self.leitor)

        resposta = self.client.get("/leitores/")

        self.assertEqual(resposta.status_code, 403)

    def test_anonimo_redirecionado_para_login(self):

        resposta = self.client.get("/livros/")

        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login/", resposta.url)