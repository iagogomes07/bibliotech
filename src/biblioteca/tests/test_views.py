from django.test import TestCase
from biblioteca.models import Usuario


class ViewsTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.admin = Usuario.objects.create_user(
            username="admin_teste",
            email="admin@exemplo.com",
            password="SenhaTeste123!",
            perfil="ADMINISTRADOR"
        )

    def test_pagina_login(self):

        resposta = self.client.get("/login/")

        self.assertEqual(resposta.status_code, 200)

    def test_login_valido(self):

        resultado = self.client.login(
            username="admin_teste",
            password="SenhaTeste123!"
        )

        self.assertTrue(resultado)

    def test_login_senha_incorreta(self):

        resultado = self.client.login(
            username="admin_teste",
            password="senhaerrada"
        )

        self.assertFalse(resultado)

    def test_login_usuario_inexistente(self):

        resultado = self.client.login(
            username="usuario_inexistente",
            password="SenhaTeste123!"
        )

        self.assertFalse(resultado)

    def test_logout(self):

        self.client.force_login(self.admin)
        self.client.logout()

        resposta = self.client.get("/livros/")

        self.assertEqual(resposta.status_code, 302)

    def test_paginas_administrativas(self):

        self.client.force_login(self.admin)

        paginas = [
            "/livros/",
            "/categorias/",
            "/leitores/",
            "/emprestimos/",
            "/usuarios/",
            "/relatorios/",
        ]

        for pagina in paginas:

            with self.subTest(pagina=pagina):

                resposta = self.client.get(pagina)

                self.assertEqual(
                    resposta.status_code,
                    200
                )