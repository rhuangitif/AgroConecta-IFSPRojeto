# Modelo de dados atual

Este documento descreve os modelos Django do AgroConecta apos as Fases 6, 7 e 10.
Os tipos abaixo correspondem aos tipos de campo Django; campos de relacao
incluem o comportamento `on_delete`.

## Contas

### `User` (Django)

Conta de autenticacao fornecida por `AUTH_USER_MODEL`. O e-mail e obtido
exclusivamente de `User.email`; nao existe copia do e-mail em `Perfil` ou
`Vendedor`.

### `Perfil`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `usuario` | OneToOneField(User) | `CASCADE`; `related_name="perfil"` |
| `telefone` | CharField(20) | Opcional |
| `cidade` | CharField(100) | Localizacao pessoal, opcional |
| `estado` | CharField(2) | UF, choices fechadas; opcional |
| `aceite_termos_em` | DateTimeField | Data/hora do aceite; nulo para contas antigas |
| `anonimizado_em` | DateTimeField | Data/hora da anonimização; nulo enquanto identificável |
| `criado_em` | DateTimeField | Gerado na criacao |
| `atualizado_em` | DateTimeField | Atualizado ao salvar |

`tipo` nao e persistido: e derivado. A existencia de `usuario.vendedor` indica
fornecedor; sem essa relacao, o perfil e de agricultor.

## Fornecedores

### `Vendedor`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `usuario` | OneToOneField(User) | `CASCADE`; `related_name="vendedor"` |
| `empresa` | CharField(150) | Nome da empresa |
| `cnpj` | CharField(14) | Unico e sem mascara; nulo após anonimização |
| `logo` | ImageField | Opcional |
| `endereco` | CharField(255) | Opcional |
| `cidade_sede` | CharField(100) | Cidade da sede, opcional |
| `uf_sede` | CharField(2) | UF da sede, choices fechadas; opcional |
| `descricao` | TextField | Opcional |
| `ativo` | BooleanField | Padrao `True` |
| `criado_em` | DateTimeField | Gerado na criacao |
| `atualizado_em` | DateTimeField | Atualizado ao salvar |

Telefone e localizacao pessoal ficam em `Perfil`; e-mail fica em `User`.
Registros de CNPJ legados sao preservados, mas CNPJs novos ou alterados sao
normalizados e validados pelo digito verificador.

## Catalogo

### `Categoria`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `nome` | CharField(80) | Unico |
| `descricao` | TextField | Opcional |
| `slug` | SlugField(90) | Obrigatorio, unico e gerado automaticamente |
| `ativa` | BooleanField | Padrao `True` |

### `Produto`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `nome` | CharField(160) | Nome do produto |
| `descricao` | TextField | Descricao |
| `categoria` | ForeignKey(Categoria) | `PROTECT`; `related_name="produtos"` |
| `fornecedor` | ForeignKey(Vendedor) | `CASCADE`; `related_name="produtos"` |
| `preco` | DecimalField(12, 2) | Valor nao negativo |
| `estoque` | DecimalField(10, 3) | Valor nao negativo; constraint no banco |
| `unidade_medida` | CharField(10) | Choices fechadas |
| `imagem` | ImageField | Opcional |
| `ativo` | BooleanField | Padrao `True`; usado para desativacao |
| `criado_em` | DateTimeField | Gerado na criacao |
| `atualizado_em` | DateTimeField | Atualizado ao salvar |

Produtos referenciados por pedidos nao sao apagados: a exclusao via instancia
os desativa. `PedidoItem.produto` usa `PROTECT`.

## Carrinho

### `Carrinho`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `usuario` | OneToOneField(User) | `CASCADE`; `related_name="carrinho"` |
| `criado_em` | DateTimeField | Gerado na criacao |
| `atualizado_em` | DateTimeField | Atualizado ao salvar |
| `total` | Property | Calculado a partir dos itens; nao e armazenado |

### `ItemCarrinho`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `carrinho` | ForeignKey(Carrinho) | `CASCADE`; `related_name="itens"` |
| `produto` | ForeignKey(Produto) | `CASCADE` |
| `quantidade` | DecimalField(10, 3) | Maior que zero |
| `adicionado_em` | DateTimeField | Gerado na inclusao |
| `subtotal` | Property | Calculado com o preco atual; nao e armazenado |

Existe uma constraint unica para o par (`carrinho`, `produto`).

## Pedidos

### `Pedido`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `usuario` | ForeignKey(User) | `PROTECT`; `related_name="pedidos"` |
| `criado_em` | DateTimeField | Gerado na criacao |
| `endereco_entrega` | CharField(255) | Opcional para registros antigos |
| `cidade_entrega` | CharField(100) | Opcional para registros antigos |
| `estado_entrega` | CharField(2) | UF com choices fechadas |
| `forma_pagamento` | CharField(20) | Pix, cartao de credito, cartao de debito ou boleto |
| `observacoes` | TextField | Opcional |
| `valor_total` | DecimalField(22, 2) | Total monetario |
| `status_legado` | CharField(20) | Coluna legada `status`, somente leitura no modelo |
| `status` | Property | Derivado dos status dos `PedidoFornecedor` |
| `itens` | Property | Consulta os itens dos fornecedores do pedido |

### `PedidoFornecedor`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `pedido` | ForeignKey(Pedido) | `CASCADE`; `related_name="fornecedores"` |
| `fornecedor` | ForeignKey(Vendedor) | `PROTECT`; `related_name="pedidos"` |
| `status` | CharField(20) | Choices de status do pedido |
| `criado_em` | DateTimeField | Gerado na criacao |
| `atualizado_em` | DateTimeField | Atualizado ao salvar |
| `valor_total` | Property | Soma dos subtotais dos itens |

Existe uma constraint unica para (`pedido`, `fornecedor`).

### `PedidoItem`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `pedido_fornecedor` | ForeignKey(PedidoFornecedor) | `CASCADE`; `related_name="itens"` |
| `pedido_legado` | ForeignKey(Pedido) | `CASCADE`; coluna legada `pedido_id`, `related_name="itens_legados"` |
| `produto` | ForeignKey(Produto) | `PROTECT`; `related_name="itens_pedido"` |
| `nome_produto` | CharField(160) | Snapshot do nome na compra |
| `unidade_medida` | CharField(10) | Snapshot da unidade na compra |
| `quantidade` | DecimalField(10, 3) | Maior que zero |
| `preco_unitario` | DecimalField(12, 2) | Snapshot do preco na compra |
| `subtotal` | DecimalField(22, 2) | Calculado ao salvar |

### `HistoricoStatus`

| Atributo | Tipo | Relacionamento / regra |
|---|---|---|
| `id` | BigAutoField | Chave primaria |
| `pedido_fornecedor` | ForeignKey(PedidoFornecedor) | `CASCADE`; `related_name="historico_status"` |
| `status_anterior` | CharField(20) | Status anterior |
| `status_novo` | CharField(20) | Status novo |
| `autor` | ForeignKey(User) | `SET_NULL`; opcional; `related_name="alteracoes_status_pedidos"` |
| `criado_em` | DateTimeField | Gerado no registro da alteracao |

O historico e criado automaticamente nas mudancas de status e nao e editavel
nem removivel pelo admin.

## Datas

O padrao de datas de criacao e atualizacao e `criado_em` / `atualizado_em`.
`ItemCarrinho.adicionado_em` identifica especificamente a inclusao do item no
carrinho.
