import os
import requests


def buscar_livro_google(isbn):

    isbn = isbn.strip().replace('-', '').replace(' ', '')

    if len(isbn) not in (10, 13):
        return {
            'erro': 'Informe um ISBN de 10 ou 13 caracteres.'
        }

    url = 'https://www.googleapis.com/books/v1/volumes'

    parametros = {
        'q': f'isbn:{isbn}',
        'maxResults': 10,
    }

    chave = os.getenv('GOOGLE_BOOKS_API_KEY')

    if chave:
        parametros['key'] = chave

    try:
        resposta = requests.get(
            url,
            params=parametros,
            timeout=10
        )

        if resposta.status_code == 429:
            return {
                'erro': 'Limite de consultas atingido. Tente novamente mais tarde.'
            }

        resposta.raise_for_status()

        dados = resposta.json()

        if not dados.get('items'):
            return {
                'erro': 'Nenhum livro encontrado com esse ISBN.'
            }

        livro = None

        for item in dados['items']:

            informacoes = item.get('volumeInfo', {})

            identificadores = informacoes.get(
                'industryIdentifiers', []
            )

            for identificador in identificadores:

                isbn_retornado = identificador.get(
                    'identifier', ''
                ).replace('-', '').replace(' ', '')

                if (
                    identificador.get('type') in ('ISBN_10', 'ISBN_13')
                    and isbn_retornado.upper() == isbn.upper()
                ):
                    livro = informacoes
                    break

            if livro is not None:
                break

        if livro is None:
            return {
                'erro': 'Nenhum livro encontrado com esse ISBN.'
            }

        data = livro.get('publishedDate', '')
        ano = data[:4] if data[:4].isdigit() else ''

        return {
            'titulo': livro.get('title', ''),
            'autor': ', '.join(livro.get('authors', [])),
            'editora': livro.get('publisher', ''),
            'ano_publicacao': ano,
            'isbn': isbn,
        }

    except requests.exceptions.Timeout:
        return {
            'erro': 'A consulta demorou demais. Tente novamente.'
        }

    except requests.exceptions.RequestException:
        return {
            'erro': 'Não foi possível consultar o Google Books.'
        }

    except (ValueError, KeyError, IndexError, TypeError):
        return {
            'erro': 'A API retornou informações inválidas.'
        }