# Prompt para o GitHub Copilot — modernização do front-end do AgroConecta (versão 2, só texto)

> **Como usar (sem enviar imagem):**
> 1. Coloque o arquivo `agroconecta-referencia-ui.html` na raiz do repositório (ou em `docs/`).
> 2. Abra o repositório no VS Code e inicie o Copilot no modo **Agente**.
> 3. Cole o texto abaixo. A referência visual está descrita em texto **e** no arquivo HTML, que o Copilot consegue ler.

---

Você é um desenvolvedor front-end sênior especializado em Django, Bootstrap, acessibilidade e design de interfaces responsivas. Sua tarefa é **implementar uma modernização completa da apresentação do AgroConecta**, um marketplace de insumos agrícolas que conecta pequenos agricultores a fornecedores.

Não entregue apenas recomendações ou exemplos isolados: edite os arquivos do projeto, mantenha o sistema funcionando e execute as verificações descritas ao final.

## 0. Referência visual obrigatória

Abra e leia o arquivo `agroconecta-referencia-ui.html` (raiz do projeto). Ele é uma maquete estática em HTML/CSS puro, sem dependências, e mostra o alvo visual em quatro telas: catálogo no desktop, catálogo no celular, detalhe do produto no celular e painel do fornecedor no desktop.

Regras sobre a referência:

- Trate-a como **alvo de aparência**, não como código a copiar. Não cole o HTML da maquete nos templates.
- Reproduza a estrutura, as proporções, as espaçamentos, as cores e os estados dos componentes.
- Use os tokens CSS do arquivo (`:root`) como base do sistema visual; os tokens já existentes no projeto devem continuar funcionando.
- Não use as imagens de exemplo, os nomes de fantasia nem os preços ilustrativos como dados reais.
- Se a maquete entrar em conflito com uma restrição de negócio do Django, a restrição vence.

## 1. Contexto técnico já existente

- Python 3.13, Django 6.1, templates Django.
- Front-end: Bootstrap 5.3.3, Font Awesome 6.6.0, fonte Manrope, Chart.js 4.4.4 no painel do fornecedor.
- CSS principal: `static/css/agroconecta.css`.
- Layout compartilhado: `templates/base.html`.
- O catálogo é a página inicial, por redirecionamento em `setup/urls.py`.
- Tokens já definidos em `:root`: `--agro-green:#176b3a`, `--agro-green-dark:#0f4e2a`, `--agro-leaf:#49a078`, `--agro-lime:#d9ed92`, `--agro-ink:#203128`, `--agro-muted:#64736b`, `--agro-light:#f2f7f1`, `--agro-white:#ffffff`, `--agro-border:#dce8df`, `--agro-shadow:0 1rem 3rem rgba(23,107,58,.10)`.
- Alguns templates estão muito compactados em poucas linhas. Reformatar faz parte da melhoria, sem alterar comportamento.

## 2. Especificação visual em texto (use isto se não conseguir abrir a maquete)

### 2.1 Tokens

```css
:root{
  /* existentes — preservar */
  --agro-green:#176b3a; --agro-green-dark:#0f4e2a; --agro-leaf:#49a078;
  --agro-lime:#d9ed92;  --agro-ink:#203128;        --agro-muted:#64736b;
  --agro-light:#f2f7f1; --agro-white:#ffffff;      --agro-border:#dce8df;
  --agro-shadow:0 1rem 3rem rgba(23,107,58,.10);

  /* novos */
  --surface-page:#f4f7f2; --surface-card:#ffffff; --surface-soft:#eef4ec; --surface-inset:#f7faf6;
  --text-strong:#16241c;  --text-body:#33463c;    --text-soft:#6b7a71;
  --line:#dfe8e0;         --line-strong:#c6d6c8;
  --focus:0 0 0 .22rem rgba(73,160,120,.32);
  --ok:#1a7f45;  --warn:#a15c00;  --warn-bg:#fff5e3;
  --danger:#a52a37; --danger-bg:#fdecee;
  --info:#1f5f8b;   --info-bg:#e9f3fa;

  --radius-sm:.45rem; --radius-md:.75rem; --radius-lg:1.05rem; --radius-pill:999px;
  --shadow-1:0 1px 2px rgba(22,36,28,.06), 0 1px 1px rgba(22,36,28,.04);
  --shadow-2:0 6px 18px rgba(22,36,28,.08);
  --shadow-3:0 14px 34px rgba(22,36,28,.13);
}
```

### 2.2 Tipografia e ritmo

- Fonte única: Manrope (400/500/600/700/800). Sem segunda família.
- Escala: 0,72rem (rótulos em caixa alta, peso 800, `letter-spacing:.06em`) · 0,80–0,86rem (apoio) · 0,92–1,0rem (corpo) · 1,15–1,25rem (título de seção, peso 800) · 1,5–1,85rem (título de página).
- Preço: peso 800, `letter-spacing:-.01em`, unidade em 0,78rem e cor `--text-soft`.
- Espaçamento base 0,25rem; use 0,5 / 0,75 / 1 / 1,25 / 1,5 / 2 / 2,75rem. Nada de valores arbitrários.
- Raio padrão de card: `--radius-md`. Botões e campos: `--radius-sm`. Pills e chips: `--radius-pill`.

### 2.3 Componentes

**Botões** — altura mínima 2,3rem; peso 700; raio `--radius-sm`; foco com `--focus`.
- Primário: fundo `--agro-green`, texto branco; hover `--agro-green-dark`.
- Secundário: fundo branco, borda `--line-strong`, texto `--agro-green-dark`.
- Suave: fundo `--surface-soft`, texto `--agro-green-dark`, sem borda.
- Destrutivo: texto/fundo `--danger`, usado só em anonimização e exclusão.
- Um único primário por bloco de ação.

**Card de produto** — fundo `--surface-card`, borda `--line`, raio `--radius-md`, sombra `--shadow-1`; no hover `--shadow-2` e `translateY(-2px)`, sem escala.
- Imagem com `aspect-ratio:4/3`, `object-fit:cover`, sem deformar.
- Selo no canto superior esquerdo: 0,68rem, peso 800, caixa alta, raio pill. Verde para destaque, `--agro-lime` com texto verde-escuro para orgânico.
- Corpo: categoria (rótulo verde-folha), nome (peso 800), fornecedor com município, descrição curta em 0,8rem, preço, estoque, linha de ações.
- Estoque: texto + ícone + cor (`--ok` disponível, `--warn` pouco, `--danger` esgotado). Nunca só cor.
- Ações: "Adicionar" primário + "Detalhes" secundário lado a lado; se esgotado, um secundário de largura total.

**Navbar** — fundo `--agro-green`, sombra discreta. Busca em campo pill de largura até 520px, fundo branco, ícone à esquerda. Links 0,86rem, peso 600, branco 82% de opacidade; item ativo com fundo `rgba(255,255,255,.16)`. Conta como chip pill com avatar de 1,5rem e seta de dropdown.

**Faixa de categorias** — barra horizontal rolável de chips (`--surface-card`, borda `--line`), chip ativo em `--agro-green` com texto branco.

**Filtros (desktop)** — coluna de 270px, card próprio, grupos separados por linha `--line`, título do grupo em 0,72rem caixa alta. Contagens em pílula `--surface-soft`. Faixa de preço com dois controles e dois campos "Mín. R$" / "Máx. R$". Botão "Limpar filtros" secundário no rodapé da coluna.

**Tabelas** — cabeçalho 0,7rem caixa alto, cor `--text-soft`; células com 0,7rem de respiro; linha de separação `--line`; números e valores em negrito.

**Etiquetas de status** — pílula com quadradinho de 0,45rem na mesma cor do texto: verde (confirmado/normal), âmbar (aguardando/em preparo), azul (entregue), vermelho (esgotado/cancelado).

**Métricas** — card com rótulo em caixa alta, valor em 1,6rem peso 800, variação em 0,76rem com seta e cor.

**Estado vazio** — borda tracejada `--line-strong`, fundo `--surface-inset`, texto de orientação + botão de ação (ex.: limpar filtros).

### 2.4 Telas

**Catálogo desktop:** navbar com busca em destaque → faixa de categorias → corpo em duas colunas (270px de filtros + grid de 3 colunas, gap 1,1rem) → cabeçalho de resultados com contagem e ordenação à direita.

**Catálogo celular:** cabeçalho verde compacto (marca + carrinho com contador) → busca de largura total → chips de categorias roláveis → barra "N produtos" + "Filtros · Ordenar" → lista de cards em coluna única, imagem de 96px à esquerda e informações à direita → barra de navegação fixa no rodapé com Início, Produtos, Carrinho e Conta, respeitando `safe-area-inset-bottom`.

**Detalhe do produto celular:** imagem quadrada → categoria + título + fornecedor → faixa `--surface-soft` com selo de produtor e prazo → preço grande + estoque → descrição → seletor de quantidade (botões de 2,4rem + campo de 3,4rem, com mín./máx. visíveis) → barra fixa com total e "Adicionar ao carrinho".

**Painel do fornecedor desktop:** título + ações → 4 cartões de métrica → duas colunas (pedidos recentes em tabela, mais largo; gráfico de status, mais estreito) → tabela de estoque baixo.

## 3. Restrições obrigatórias — não quebrar o Django

1. Preserve todas as rotas, nomes de URL, views, models, permissões, regras de negócio e fluxos existentes.
2. Não altere banco de dados, migrações, autenticação, cálculo de valores, estoque, recomendações ou transições de status.
3. Não migre para React, Tailwind ou outro framework. Continue com templates Django, Bootstrap, CSS e JavaScript simples.
4. Preserve todos os `{% url %}`, variáveis de contexto, filtros customizados, condicionais de perfil e blocos de template.
5. Preserve `{% csrf_token %}`, métodos HTTP, `action` dos formulários, nomes dos campos, valores, validações, mensagens de erro e o campo oculto `next` no login.
6. No formulário de produto, preserve `enctype="multipart/form-data"`.
7. No cadastro, preserve o JavaScript que mostra/esconde os campos de fornecedor e seus atributos `required`/`aria-hidden`.
8. Não substitua campos renderizados pelo Django por HTML fixo que deixe de enviar os dados corretamente.
9. Não remova nem simplifique o alerta especial de transição de status em `templates/base.html`.
10. Não adicione dependências pesadas, imagens externas de placeholder ou chamadas desnecessárias a CDNs.
11. Não exponha dados, tokens ou variáveis de ambiente no HTML ou JavaScript.
12. Se uma melhoria exigir alteração de back-end, não mude a regra silenciosamente: explique a necessidade antes de fazer a alteração mínima.

## 4. Sistema visual e CSS

Reorganize `static/css/agroconecta.css` como um pequeno sistema de design, mantendo compatibilidade com o Bootstrap:

- Amplie e organize os tokens existentes conforme a seção 2.1, mantendo os nomes atuais para não quebrar usos existentes.
- Defina estilos consistentes para botões, cards, badges, formulários, tabelas, alertas, navegação, estados vazios e métricas.
- Centralize padrões repetidos em classes reutilizáveis, sem duplicar regras em cada template.
- Reduza estilos inline e usos desnecessários de `!important`.
- Estados `:hover`, `:focus-visible`, `:disabled` e `:active` claros.
- Contraste mínimo WCAG AA e foco visível em links, botões, campos e controles de menu.
- Áreas de toque de aproximadamente 44 × 44 px em ações importantes no celular.
- Respeite `prefers-reduced-motion`; nenhuma informação depende de animação.
- Nunca comunique disponibilidade, erro ou status só por cor: combine texto, ícone e/ou forma.
- CSS enxuto, organizado por seções com comentários úteis.

## 5. Layout compartilhado e navegação

Em `templates/base.html`:

- Link "Pular para o conteúdo" e `id` apropriado no conteúdo principal.
- Reorganize a navbar para reduzir a disputa de atenção quando o usuário tem várias funções.
- Separe navegação principal, ações de compra e ações da conta; dropdown de conta usando só o que o Bootstrap já oferece.
- Preserve exatamente as condições existentes para agricultor, fornecedor (`user.vendedor`) e administrador (`user.is_staff`).
- Mantenha Carrinho, Meus pedidos, Painel, Meus produtos, Pedidos recebidos, Recomendações e Administração acessíveis aos mesmos usuários de hoje.
- Marque visualmente a seção ativa com informações já disponíveis no request/template, sem criar URLs novas.
- No menu móvel, agrupe os links em vez de uma coluna longa; logout continua formulário POST com CSRF.
- Na ausência de barra inferior nativa, implemente a navegação inferior do celular com HTML/CSS próprios, sem nova dependência.
- Melhore o rodapé mantendo Termos de Uso e Política de Privacidade; pode haver uma frase curta sobre o propósito, sem inventar contato, endereço ou redes sociais.
- Mantenha os blocos `title`, `extra_css`, `content` e `extra_js` funcionando; se útil, acrescente bloco opcional de descrição para SEO.
- Mensagens do Django legíveis e consistentes, preservando tags e comportamento de fechamento.

## 6. Melhorias por página

### Catálogo — `templates/produtos/catalogo.html`
- Busca em destaque; demais filtros mais fáceis de entender.
- Desktop: grade equilibrada. Celular: filtros em painel recolhível/offcanvas do Bootstrap, com o formulário GET e todos os campos funcionando.
- Preserve busca, categoria, fornecedor, ordenação, preço mínimo, preço máximo, disponibilidade e limpar filtros.
- Cards padronizados: imagem em proporção consistente, categoria, nome, fornecedor, descrição, preço, unidade, estoque, disponibilidade e CTA visível.
- O card deve parecer uma unidade visual só, sem links aninhados nem ação principal escondida.
- Estado vazio com orientação para limpar filtros, sem alterar a consulta.
- Exiba a contagem recebida pelo contexto sem sugerir paginação inexistente.

### Detalhe do produto — `templates/produtos/detalhe.html`
- Hierarquia clara entre imagem, categoria, produto, fornecedor, descrição, preço, unidade e estoque.
- Compra em destaque; quantidade e botão confortáveis no celular.
- Preserve `min`, `max`, `step`, valor inicial e todas as condições de autenticação/estoque.
- Troque o estilo inline do fallback de imagem por uma classe reutilizável.

### Autenticação e conta
Arquivos: `templates/contas/login.html`, `cadastro.html`, `perfil.html`, `editar_perfil.html`, `anonimizar.html`.
- Melhore hierarquia, largura dos formulários, agrupamento de seções, textos de ajuda e apresentação dos erros.
- Em cadastro e edição, agrupe campos em blocos lógicos sem alterar a ordem necessária à validação nem o comportamento condicional de fornecedor.
- Preserve os IDs dos erros e a associação com `aria-describedby`.
- No perfil, facilite a leitura dos dados pessoais e da empresa, mantendo Editar perfil e Anonimizar conta visualmente distintos.
- Anonimização continua com aparência destrutiva e sem destaque indevido.

### Carrinho — `templates/carrinho/ver.html`
- Produto, fornecedor, preço unitário, quantidade, subtotal e remoção fáceis de comparar.
- No celular, reorganize cada item sem sobreposição e sem tabela ilegível.
- Mantenha separados os formulários de atualizar quantidade, remover item e finalizar pedido; nunca aninhe formulários.
- Destaque resumo, total e finalização sem esconder entrega e pagamento.
- Preserve o estado vazio e o acesso ao catálogo.

### Pedidos
Arquivos: `templates/pedidos/meus_pedidos.html`, `recebidos.html`, `detalhe.html`.
- Aparência consistente de status, mantendo os textos gerados pelo Django.
- Tabelas boas no desktop e leitura utilizável no celular, sem ocultar colunas essenciais.
- Em recebidos, mantenha o select de status e o botão de salvar associados ao pedido correto, com nomes acessíveis.
- No detalhe, organize fornecedor, itens, valores, endereço, pagamento, observações e histórico cronológico.
- Preserve todos os dados de snapshot dos itens e os históricos por fornecedor.

### Painéis
Arquivos: `templates/dashboard/agricultor.html`, `fornecedor.html`, `administrador.html`.
- Padronize cabeçalhos, métricas, cards, listas recentes e ações.
- Agricultor: recomendações e últimos pedidos em foco, com links para catálogo e carrinho.
- Fornecedor: total de produtos, ativos, pedidos, total vendido, pedidos recentes, estoque baixo e gráfico de status.
- Preserve o gráfico Chart.js e os dados `status_labels`/`status_values`; melhore só apresentação, responsividade, cores e fallback acessível.
- Administrador: métricas, vendas, ranking e acesso ao `/admin/`.
- Números e valores se destacam sem depender só do verde.
- Não invente métricas, gráficos ou dados fora do contexto.

### Produtos do fornecedor e recomendações
Arquivos: `templates/produtos/meus_produtos.html`, `form.html`, `templates/recomendacoes/painel.html`, `mais_vendidos.html`.
- Gestão de produtos mais escaneável: estoque baixo, status e ações claros.
- Mantenha a confirmação de exclusão/desativação e a diferença de comportamento para produtos com vendas.
- Formulário de produto com agrupamento e textos de ajuda, preservando upload de imagem e switch de ativo.
- Reutilize os padrões visuais de produto nas recomendações e no ranking, sem alterar a lógica de recomendação ou ranking.
- Preserve todas as mensagens sobre a origem das recomendações.

## 7. Responsividade e acessibilidade

Valide em 320, 375, 768, 1024 e 1440 px.
- Sem rolagem horizontal da página inteira.
- Tabelas extensas podem usar `table-responsive`, mas continuam compreensíveis; quando fizer sentido, apresentação em cards só no CSS/markup responsivo, sem remover dados.
- Botões e campos nunca cortados ou sobrepostos.
- Um único `h1` principal por página e hierarquia coerente de headings.
- Ícone sem texto precisa de nome acessível ou de marcação de decorativo quando houver texto equivalente.
- Imagens com texto alternativo adequado e proporções que evitem saltos de layout.
- Links distinguíveis; controles desabilitados parecem desabilitados.
- Não remova mensagens, textos ou informações essenciais para caber na tela.

## 8. Qualidade e organização

- Reformate templates muito compactados para HTML/Django legível, com indentação consistente.
- Extraia só os includes que realmente se repetem; não crie dezenas de fragmentos.
- Se criar includes, mantenha explícitas as variáveis usadas e confirme que os filtros customizados são carregados onde necessário.
- Não altere textos de negócio sem necessidade. Corrija só acentuação evidente em textos já existentes, como "histórico", "há" e "recomendações", sem mudar o significado.
- Não adicione modo escuro, troca de tema ou funcionalidades fora do escopo.
- Ao finalizar, remova ou deixe fora do versionamento a maquete de referência, se o projeto preferir.

## 9. Ordem de implementação

1. Leia `agroconecta-referencia-ui.html`, os templates e o CSS atuais; registre as variáveis e condicionais a preservar.
2. Atualize o sistema visual em `static/css/agroconecta.css` e o layout em `templates/base.html`.
3. Atualize catálogo, detalhe e carrinho.
4. Atualize autenticação, conta e formulários.
5. Atualize pedidos, painéis, produtos do fornecedor e recomendações.
6. Revise todos os templates para confirmar que nenhum bloco, CSRF, campo, URL ou condicional foi perdido.
7. Execute as verificações e corrija qualquer regressão antes de finalizar.

## 10. Verificações obrigatórias

Na raiz do projeto:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Depois, suba o servidor com dados de demonstração e verifique visualmente, quando o ambiente permitir:
`/`, `/produtos/`, login, cadastro, detalhe de produto, carrinho vazio e com itens, meus pedidos e detalhe do pedido, perfil e edição, painel do agricultor, painel do fornecedor, produtos do fornecedor, pedidos recebidos, painel administrativo, recomendações e mais vendidos.

Confirme que:
- Login, logout e cadastro continuam funcionando.
- Os filtros do catálogo continuam usando GET e retornando resultados.
- Adicionar, atualizar e remover itens do carrinho continuam funcionando.
- A finalização do pedido continua funcionando.
- Cada perfil vê somente os links e ações permitidos antes da mudança.
- O formulário condicional de fornecedor continua funcionando.
- O gráfico do fornecedor não apresenta erro de JavaScript.
- Não há erros de template, arquivos estáticos ausentes nem problemas de console.

## 11. Entrega esperada

1. Resumo objetivo das melhorias visuais e de usabilidade.
2. Lista dos arquivos alterados.
3. Resultado real dos comandos de verificação e dos fluxos testados.
4. Qualquer item que não tenha sido possível testar, declarado explicitamente.

Prioridade máxima: **o front-end deve ficar mais moderno, claro, responsivo e acessível sem alterar o comportamento funcional do AgroConecta.**
