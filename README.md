# Mestre do Claude — Do Prompt ao Agente

Curso prático em português com 81 aulas e 12 projetos guiados em 4 trilhas:

1. **A arte do prompt**: pedir bem, dar contexto, iterar, Projetos, memória, arquivos e tarefas complexas.
2. **Ferramentas e extensões**: pesquisa, artifacts, conectores, MCP, skills, plugins, Claude no Chrome e automações.
3. **Construindo com o Claude**: Claude Code, API, tool use, subagentes, hooks, Agent SDK e servidor MCP próprio.
4. **Especialista em IA**: arquitetura, engenharia de contexto, agentes autônomos, GraphRAG, LLMs locais, quantização, evals, efeito de rede de dados e o ecossistema da Coreia do Sul.

O curso é um app web (PWA): funciona no navegador, pode ser instalado no celular como aplicativo e abre sem internet depois do primeiro acesso.

Desenvolvido por Josué Silveira.

## Publicar no GitHub Pages

1. Crie um repositório novo no GitHub (por exemplo, `mestre-do-claude`).
2. Envie todos os arquivos desta pasta para a raiz do repositório. Pelo site: **Add file › Upload files** e arraste tudo, inclusive o arquivo `.nojekyll`.
3. Vá em **Settings › Pages**. Em *Source*, escolha **Deploy from a branch**, branch `main`, pasta `/ (root)`, e salve.
4. Em um ou dois minutos o curso estará em `https://SEU-USUARIO.github.io/mestre-do-claude/`.

Pelo terminal:

```bash
git init
git add .
git commit -m "Curso Mestre do Claude"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/mestre-do-claude.git
git push -u origin main
```

## Instalar como aplicativo

- **Android (Chrome):** abra o link, toque no menu ⋮ e em **Instalar app** ou **Adicionar à tela inicial**.
- **iPhone (Safari):** abra o link, toque em **Compartilhar** e em **Adicionar à Tela de Início**.
- **Computador (Chrome ou Edge):** clique no ícone de instalar na barra de endereço.

### Gerar um app para a Play Store (opcional)

Com o site já publicado no GitHub Pages, cole o link em [PWABuilder](https://www.pwabuilder.com). Ele gera o pacote Android (e outros) a partir do PWA. Para publicar na Play Store, você precisa de uma conta de desenvolvedor do Google.

## Editar o conteúdo

O conteúdo fica em `fonte/`, em texto simples:

| Arquivo | O que tem |
| --- | --- |
| `t1.txt` a `t4.txt` | As trilhas, níveis, módulos e aulas |
| `glossario.txt` | Termos do glossário (`termo|definição`) |
| `projetos.txt` | Os 12 projetos guiados: passos (`#`), campos (`? id|rótulo|exemplo`), prompts com `{{id}}` e checklists (`[ ]`) |
| `template.html` | Visual e funcionamento da página |
| `build.py` | Junta tudo e gera o `index.html` |

Marcações usadas nas aulas:

- `## Título` vira subtítulo
- `:conceito`, `:exemplo`, `:cuidado`, `:status`, `:dica` e `:analogia` viram caixas destacadas
- `>>> Título` … `<<<` vira um prompt pronto com botão Copiar (e entra na Biblioteca de prompts)
- três crases antes e depois viram um bloco de código
- `{termo}` ou `{termo|texto}` liga ao glossário
- `[oficial]`, `[prática da comunidade]` e `[opinião]` viram etiquetas

Depois de editar, rode:

```bash
cd fonte
python3 build.py
```

Isso gera um novo `index.html` na raiz. Antes de enviar ao GitHub, aumente a versão em `sw.js` (`mestre-claude-v1` → `v2`) para os aplicativos instalados baixarem a atualização.

## Aviso

Os recursos do Claude mudam rápido. As aulas foram revisadas em dezembro de 2026, mas nem todo exemplo, preço e link foi conferido. Antes de seguir um comando ou um preço, confira em [docs.claude.com](https://docs.claude.com), [code.claude.com/docs](https://code.claude.com/docs) e [support.claude.com](https://support.claude.com).
