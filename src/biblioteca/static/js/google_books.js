document.addEventListener("DOMContentLoaded", function () {

    const botao = document.getElementById("btn-buscar-isbn");
    const campoIsbn = document.getElementById("isbn_busca");
    const mensagem = document.getElementById("google-books-mensagem");

    if (!botao || !campoIsbn || !mensagem) {
        return;
    }

    function mostrarMensagem(texto, tipo) {
        mensagem.textContent = texto;
        mensagem.className = tipo;
    }

    botao.addEventListener("click", async function () {

        const isbn = campoIsbn.value.trim()
            .replace(/[\s-]/g, "");

        if (!/^(?:\d{9}[\dXx]|\d{13})$/.test(isbn)) {
            mostrarMensagem(
                "Informe um ISBN válido de 10 ou 13 caracteres.",
                "google-erro"
            );
            return;
        }

        botao.disabled = true;
        botao.textContent = "Buscando...";

        mostrarMensagem(
            "Consultando Google Books...",
            "google-info"
        );

        try {

            const url = botao.dataset.url;

            const resposta = await fetch(
                `${url}?isbn=${encodeURIComponent(isbn)}`,
                {
                    headers: {
                        "Accept": "application/json"
                    }
                }
            );

            if (resposta.redirected) {
                throw new Error("Sessão expirada. Entre novamente.");
            }

            const dados = await resposta.json();

            if (!resposta.ok || dados.erro) {
                throw new Error(
                    dados.erro || "Não foi possível consultar o livro."
                );
            }

            const campos = {
                id_isbn: dados.isbn,
                id_titulo: dados.titulo,
                id_autor: dados.autor,
                id_editora: dados.editora,
                id_ano_publicacao: dados.ano_publicacao
            };

            for (const [id, valor] of Object.entries(campos)) {

                const campo = document.getElementById(id);

                if (campo && valor !== undefined && valor !== null) {
                    campo.value = valor;
                }
            }

            mostrarMensagem(
                "Livro encontrado! Confira e complete os dados.",
                "google-sucesso"
            );

        } catch (erro) {

            mostrarMensagem(
                erro.message || "Erro ao consultar Google Books.",
                "google-erro"
            );

        } finally {

            botao.disabled = false;
            botao.textContent = "Buscar livro";

        }
    });
});