# Modo Acadêmico

Página de análise dos dados do Quanto Custa? com filtros, correlações, relações entre empresas,
série histórica e transparência. Destino: `quantocustaum.com/modo-academico`, **fora do menu** e
sem indexação (`noindex`), liberada quando o dono decidir.

## Como abrir no computador
1. Baixe esta pasta (ou clone o repositório).
2. Dê dois cliques em `index.html`. Não precisa de internet nem de servidor.

## Atualizar os dados
Com Python 3 instalado, na pasta do projeto:

```bash
python3 atualizar.py
```

O comando baixa `estados`, `totais_hub`, `destaques` e `indice` do site e regrava `dados/dados.js`.

## Estrutura
- `index.html`, `estilo.css`, `app.js`: a página (sem bibliotecas externas).
- `dados/dados.js`: foto dos dados, gerada por `atualizar.py`. Não editar à mão.
- `atualizar.py`: gera a foto.

## Publicação (quando liberar)
A página deve ir para uma pasta `modo-academico/` do repositório do hub
(`projetoquantocusta1-alt.github.io`), no mesmo padrão de `indice/`. Ela **não** entra em
`menu.js` nem em `sitemap.xml`. Antes de publicar, confirmar o `noindex` na página.

## Aviso importante
- Sem senha: quem tiver o link consegue abrir. "Não listado" quer dizer fora do menu, não privado.
- O repositório está **público** no GitHub: o código e a foto dos dados podem ser vistos por qualquer pessoa.
  Para que só o dono veja o código, o repositório precisa ser privado.
