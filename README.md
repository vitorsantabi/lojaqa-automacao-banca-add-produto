# LojaQA · Módulo 10 — CRUD de produtos e limpeza dos dados

FAP 2026 · Prof. Alison Melo

A suíte usa Playwright e TypeScript para testar o painel do lojista e a API da LojaQA. São quatro testes de API e dois de interface. A [apresentação](presentation/) inclui [slides em PDF](presentation/apresentacao-slides.pdf), [versão editável](presentation/apresentacao-slides.pptx) e [roteiro](presentation/roteiro-fala.md).

## Executar a suíte completa

Use Node.js 22, npm, Python 3.9 ou superior para o empacotamento e acesso à internet. Na raiz do projeto, instale as versões do arquivo de dependências e o Chromium.

```bash
npm ci
npx playwright install chromium
```

Por padrão, a suíte usa o [painel da turma](https://alisonmelo.github.io/tioalison-pe-t4-fap26/projetos-base/01-sistema-login/painel.html), a API em nuvem e as contas de demonstração dos arquivos Postman. Para usar outras contas de teste, configure localmente `SELLER_EMAIL`, `SELLER_PASSWORD`, `CLIENT_EMAIL` e `CLIENT_PASSWORD` em `.env`. Ao mudar de ambiente, ajuste `API_BASE_URL` e `LOJAQA_PANEL_URL` em conjunto. Confira se a interface usa a mesma API.

Guarde os resultados que deseja preservar antes de executar a limpeza. Em um terminal Bash ou Zsh, rode os comandos abaixo a partir da raiz.

```bash
rm -rf playwright-report test-results
npx playwright test
python3 scripts/empacotar.py
```

Execute o último comando mesmo que algum caso falhe. O arquivo **Equipe_Modulo10_Relatorios.zip** reúne os relatórios e as evidências da execução. O script mantém os originais locais, torna os caminhos do JSON relativos à raiz do pacote e oculta senhas de teste, tokens JWT e valores de cookies nos traces. Revise o material antes de compartilhar, sobretudo se tiver usado contas próprias.

## Consultar as evidências

Extraia o ZIP e execute `npx playwright show-report playwright-report` no diretório que contém as duas pastas. Abra o caso desejado para consultar passos, anexos e timeline. Também é possível abrir um trace com `npx playwright show-trace caminho/para/trace.zip`.

| Caminho | Conteúdo |
| --- | --- |
| `playwright-report/index.html` | Relatório interativo com os anexos em `data/` e o visualizador em `trace/` |
| `test-results/results.json` | Status, duração, erros e caminhos das evidências por teste |
| `test-results/<caso>/` | Vídeo WebM, screenshot PNG e `trace.zip`, tanto no sucesso quanto na falha |

O terminal também lista os resultados. Os testes E2E gravam o site em uso. Nos testes de API, a [fixture de evidências](fixtures/api.fixture.ts) exibe no Chromium o método, o caminho e o status das requisições feitas pelo próprio teste. As asserções usam as respostas recebidas pelo `APIRequestContext`. Os detalhes estão no trace.

## Casos de teste

| Caso | Ação | Resultado esperado |
| --- | --- | --- |
| CT-E2E-10-01 | Cadastrar, editar e excluir pelo painel | POST 201, estoque de 12 para 27, DELETE 200 e ausência do item na tela e na API |
| CT-API-10-01 | Criar, listar, editar e excluir pela API | POST 201, GET 200, PUT 200 com estoque 25, DELETE 200 e ausência na consulta final |
| CT-API-10-02 | Tentar uma exclusão sem permissão | HTTP 403 com mensagem de erro em JSON |
| CT-API-10-03 | Cadastrar sem nome | HTTP 400 com mensagem de erro em JSON |
| CT-EXT-API-01 | Consultar o CEP 01001-000 no ViaCEP | HTTP 200 e endereço de São Paulo, SP |
| CT-EXT-E2E-01 | Pesquisar Recife na Wikipédia | URL do artigo e título Recife |

Os códigos 400 e 403 são resultados esperados dos casos negativos. O CT-API-10-02 procura os produtos protegidos indicados no contrato. Na ausência deles, cria um item temporário, tenta excluí-lo com o perfil de cliente, confere que ele permanece no catálogo e faz a limpeza como lojista. Essa alternativa valida a permissão do perfil. A proteção específica dos produtos oficiais só é verificada quando eles estão disponíveis.

## Organização dos testes

- [Configuração](playwright.config.ts) com um worker, sem retentativas, três formatos de relatório e capturas sempre ligadas.
- [Autenticação](fixtures/auth.fixture.ts) via API uma vez por worker. O login prepara a sessão do lojista.
- [Page Object](pages/Modulo10Page.ts) para as interações com o painel. Os arquivos em [tests/e2e](tests/e2e/) e [tests/api](tests/api/) contêm as asserções e a limpeza de produtos temporários.
- [Contrato OpenAPI e coleções Postman](reference/) e [projeto da turma](https://github.com/alisonmelo/tioalison-pe-t4-fap26).

Para a demonstração, use `npm run test:e2e`, `npm run test:api` ou `npm run test:externos`. Esses comandos executam subconjuntos da suíte e podem substituir os relatórios locais. Guarde o ZIP completo antes de usá-los.
