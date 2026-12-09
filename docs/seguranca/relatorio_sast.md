# Relatório de Segurança — BiblioTech

**Data:** 08/12/2026

## 1. Objetivo

Identificar possíveis vulnerabilidades no código-fonte, nas dependências e nas configurações de segurança do sistema BiblioTech.

## 2. Ferramentas utilizadas

- Bandit: análise estática do código Python (SAST).
- Pip-audit: auditoria das dependências.
- Django Security Check: verificação das configurações de segurança.

## 3. Resultado inicial do Bandit

- Linhas analisadas: 1.516.
- Alertas de severidade baixa: 0.
- Alertas de severidade média: 0.
- Alertas de severidade alta: 0.

A pasta de testes automatizados foi excluída do escopo da análise.

## 4. Problemas identificados pelo Django

| Problema | Correção aplicada |
|---|---|
| DEBUG ativado | Controle por variável de ambiente |
| ALLOWED_HOSTS vazio | Configuração por variável de ambiente |
| HTTPS não obrigatório | Redirecionamento HTTPS em produção |
| Cookie de sessão inseguro | SESSION_COOKIE_SECURE |
| Cookie CSRF inseguro | CSRF_COOKIE_SECURE |
| HSTS não configurado | SECURE_HSTS_SECONDS = 3600 |

## 5. Resultado após as correções

Os seis avisos iniciais foram resolvidos. Permaneceram dois novos avisos relacionados ao HSTS em subdomínios e ao HSTS Preload.

Essas configurações foram adiadas até a definição da hospedagem e a validação do HTTPS.

## 6. Proteção de informações sensíveis

O arquivo .env, o banco de dados local e o ambiente virtual estão configurados para serem ignorados pelo Git.

## 7. Auditoria de dependências

Relatório disponível em pip_audit_inicial.json. Resultado pendente de conferência.

## 8. Evidências

- bandit_inicial.json
- bandit_final.json
- pip_audit_inicial.json
- django_check_inicial.txt
- django_check_final.txt
- versoes.txt

## 9. Conclusão

As análises realizadas permitiram identificar e corrigir configurações inadequadas para produção. A análise dinâmica de segurança (DAST) e a validação do HTTPS serão realizadas após a publicação da aplicação.

A ausência de alertas no Bandit não garante a inexistência de vulnerabilidades.