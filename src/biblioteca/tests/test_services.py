from unittest.mock import patch

import requests

from django.test import SimpleTestCase

from biblioteca.services import buscar_livro_google


class GoogleBooksTest(SimpleTestCase):

    @patch("biblioteca.services.requests.get")
    def test_livro_encontrado(self, mock_get):

        mock_get.return_value.status_code = 200

        mock_get.return_value.json.return_value = {
            "items": [
                {
                    "volumeInfo": {
                        "title": "Clean Code",
                        "authors": ["Robert C. Martin"],
                        "publisher": "Pearson Education",
                        "publishedDate": "2009",
                        "industryIdentifiers": [
                            {
                                "type": "ISBN_13",
                                "identifier": "9780132350884"
                            }
                        ]
                    }
                }
            ]
        }

        resultado = buscar_livro_google("9780132350884")

        self.assertEqual(resultado["titulo"], "Clean Code")
        self.assertEqual(resultado["autor"], "Robert C. Martin")
        self.assertEqual(resultado["ano_publicacao"], "2009")
        self.assertNotIn("erro", resultado)

    @patch("biblioteca.services.requests.get")
    def test_isbn_invalido(self, mock_get):

        resultado = buscar_livro_google("123")

        self.assertIn("erro", resultado)
        mock_get.assert_not_called()

    @patch("biblioteca.services.requests.get")
    def test_livro_nao_encontrado(self, mock_get):

        mock_get.return_value.status_code = 200

        mock_get.return_value.json.return_value = {
            "totalItems": 0
        }

        resultado = buscar_livro_google("9788576082675")

        self.assertIn("erro", resultado)
        self.assertIn("Nenhum livro", resultado["erro"])

    @patch("biblioteca.services.requests.get")
    def test_timeout(self, mock_get):

        mock_get.side_effect = requests.exceptions.Timeout

        resultado = buscar_livro_google("9780132350884")

        self.assertIn("erro", resultado)
        self.assertIn("demorou", resultado["erro"])

    @patch("biblioteca.services.requests.get")
    def test_falha_de_conexao(self, mock_get):

        mock_get.side_effect = (
            requests.exceptions.ConnectionError
        )

        resultado = buscar_livro_google("9780132350884")

        self.assertIn("erro", resultado)

    @patch("biblioteca.services.requests.get")
    def test_limite_de_requisicoes(self, mock_get):

        mock_get.return_value.status_code = 429

        resultado = buscar_livro_google("9780132350884")

        self.assertIn("erro", resultado)
        self.assertIn("Limite", resultado["erro"])

    @patch("biblioteca.services.requests.get")
    def test_resposta_invalida(self, mock_get):

        mock_get.return_value.status_code = 200

        mock_get.return_value.json.side_effect = ValueError

        resultado = buscar_livro_google("9780132350884")

        self.assertIn("erro", resultado)

    @patch("biblioteca.services.requests.get")
    def test_informacoes_incompletas(self, mock_get):

        mock_get.return_value.status_code = 200

        mock_get.return_value.json.return_value = {
            "items": [
                {
                    "volumeInfo": {
                        "title": "Livro Teste",
                        "industryIdentifiers": [
                            {
                                "type": "ISBN_13",
                                "identifier": "9780132350884"
                            }
                        ]
                    }
                }
            ]
        }

        resultado = buscar_livro_google("9780132350884")

        self.assertEqual(resultado["titulo"], "Livro Teste")
        self.assertEqual(resultado["autor"], "")
        self.assertEqual(resultado["editora"], "")
        self.assertEqual(resultado["ano_publicacao"], "")

    @patch("biblioteca.services.requests.get")
    def test_isbn_retornado_diferente(self, mock_get):

        mock_get.return_value.status_code = 200

        mock_get.return_value.json.return_value = {
            "items": [
                {
                    "volumeInfo": {
                        "title": "Livro incorreto",
                        "industryIdentifiers": [
                            {
                                "type": "ISBN_13",
                                "identifier": "9780547928227"
                            }
                        ]
                    }
                }
            ]
        }

        resultado = buscar_livro_google("9780132350884")

        self.assertIn("erro", resultado)
        self.assertNotIn("titulo", resultado)