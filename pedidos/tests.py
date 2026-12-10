from decimal import Decimal

from django.test import TestCase
from django.test import TransactionTestCase

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse

from carrinho.models import Carrinho, ItemCarrinho
from contas.models import Perfil
from .models import HistoricoStatus
from produtos.models import Categoria, Produto
from vendedores.models import Vendedor

from .models import Pedido, PedidoFornecedor
from .forms import PedidoForm

User = get_user_model()

CHECKOUT_DATA = {
	'endereco_entrega': 'Rua das Flores, 123',
	'cidade_entrega': 'Maceio',
	'estado_entrega': 'AL',
	'forma_pagamento': Pedido.FormaPagamento.PIX,
	'observacoes': 'Entregar pela manha',
}


class PedidoTests(TestCase):
	def setUp(self):
		self.usuario = User.objects.create_user(
			username='agricultor@teste.local',
			password='Senha#2026',
		)
		Perfil.objects.create(usuario=self.usuario)
		fornecedor_user = User.objects.create_user(
			username='fornecedor@teste.local',
			password='Senha#2026',
		)
		Perfil.objects.create(usuario=fornecedor_user)
		fornecedor = Vendedor.objects.create(
			usuario=fornecedor_user,
			empresa='Fornecedor',
			cnpj='12345678000438',
			endereco='Rua D',
			cidade_sede='Maceio',
			uf_sede='AL',
		)
		self.fornecedor = fornecedor
		categoria = Categoria.objects.create(nome='Ferramentas', slug='ferramentas')
		self.produto = Produto.objects.create(
			nome='Enxada',
			descricao='Descricao',
			categoria=categoria,
			fornecedor=fornecedor,
			preco=25,
			estoque=5,
		)
		self.client.login(username=self.usuario.username, password='Senha#2026')

	def adicionar_ao_carrinho(self, quantidade):
		self.client.post(
			reverse('carrinho:adicionar', args=[self.produto.pk]),
			{'quantidade': quantidade},
		)

	def test_formulario_de_checkout_exige_uf_de_entrega(self):
		dados = dict(CHECKOUT_DATA, estado_entrega='')
		form = PedidoForm(data=dados)

		self.assertFalse(form.is_valid())
		self.assertIn('estado_entrega', form.errors)

	def test_checkout_exibe_logos_das_formas_de_pagamento(self):
		self.adicionar_ao_carrinho(1)

		response = self.client.get(reverse('carrinho:ver'))

		for logo in (
			'images/pagamentos/pix.svg',
			'images/pagamentos/cartao.svg',
			'images/pagamentos/boleto.svg',
		):
			self.assertContains(response, logo)
		self.assertContains(response, 'type="radio"')

	def test_formulario_de_pedido_rejeita_forma_de_pagamento_desconhecida(self):
		pedido = Pedido(
			usuario=self.usuario,
			forma_pagamento='cripto',
		)

		with self.assertRaises(ValidationError):
			pedido.full_clean()

	def test_finalizacao_cria_pedido_reduz_estoque_e_limpa_carrinho(self):
		self.adicionar_ao_carrinho(2)

		response = self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)

		pedido = Pedido.objects.get(usuario=self.usuario)
		self.produto.refresh_from_db()
		self.assertRedirects(response, reverse('pedidos:detalhe', args=[pedido.pk]))
		self.assertEqual(pedido.valor_total, 50)
		self.assertEqual(pedido.endereco_entrega, CHECKOUT_DATA['endereco_entrega'])
		self.assertEqual(pedido.forma_pagamento, Pedido.FormaPagamento.PIX)
		self.assertEqual(pedido.observacoes, CHECKOUT_DATA['observacoes'])
		self.assertEqual(pedido.itens.get().preco_unitario, 25)
		self.assertEqual(pedido.fornecedores.count(), 1)
		self.assertEqual(pedido.fornecedores.get().itens.count(), 1)
		self.assertEqual(self.produto.estoque, 3)
		self.assertEqual(Carrinho.objects.get(usuario=self.usuario).itens.count(), 0)

	def test_finalizacao_calcula_quantidade_fracionaria_e_subtotal(self):
		self.produto.unidade_medida = 'kg'
		self.produto.save(update_fields=['unidade_medida'])
		self.adicionar_ao_carrinho('0.125')

		response = self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)

		pedido = Pedido.objects.get(usuario=self.usuario)
		item = pedido.itens.get()
		self.produto.refresh_from_db()
		self.assertRedirects(response, reverse('pedidos:detalhe', args=[pedido.pk]))
		self.assertEqual(item.quantidade, Decimal('0.125'))
		self.assertEqual(item.subtotal, Decimal('3.13'))
		self.assertEqual(item.nome_produto, 'Enxada')
		self.assertEqual(item.unidade_medida, 'kg')
		self.assertEqual(pedido.valor_total, Decimal('3.13'))
		self.assertEqual(self.produto.estoque, Decimal('4.875'))

	def test_checkout_separa_itens_e_status_por_fornecedor(self):
		outro_fornecedor_user = User.objects.create_user(
			username='outro-fornecedor@teste.local',
			password='Senha#2026',
		)
		Perfil.objects.create(
			usuario=outro_fornecedor_user,
		)
		outro_fornecedor = Vendedor.objects.create(
			usuario=outro_fornecedor_user,
			empresa='Outro fornecedor',
			cnpj='12345678000519',
			endereco='Rua E',
			cidade_sede='Maceio',
			uf_sede='AL',
		)
		outro_produto = Produto.objects.create(
			nome='Semente',
			descricao='Descricao',
			categoria=self.produto.categoria,
			fornecedor=outro_fornecedor,
			preco=10,
			estoque=5,
		)
		self.adicionar_ao_carrinho(1)
		self.client.post(
			reverse('carrinho:adicionar', args=[outro_produto.pk]),
			{'quantidade': 2},
		)

		response = self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)

		pedido = Pedido.objects.get(usuario=self.usuario)
		self.assertRedirects(response, reverse('pedidos:detalhe', args=[pedido.pk]))
		self.assertEqual(pedido.fornecedores.count(), 2)
		self.assertEqual(pedido.itens.count(), 2)
		pedido_a = pedido.fornecedores.get(fornecedor=self.fornecedor)
		pedido_b = pedido.fornecedores.get(fornecedor=outro_fornecedor)
		self.assertEqual(pedido_a.itens.count(), 1)
		self.assertEqual(pedido_b.itens.count(), 1)

		self.client.logout()
		self.client.login(username='fornecedor@teste.local', password='Senha#2026')
		response = self.client.get(reverse('pedidos:recebidos'))
		self.assertEqual(response.status_code, 200)
		self.assertEqual(len(response.context['pedidos']), 1)
		self.assertEqual(response.context['pedidos'][0].fornecedor, self.fornecedor)
		response = self.client.post(
			reverse('fornecedor_pedido_status', args=[pedido_a.pk]),
			{'status': PedidoFornecedor.Status.CONFIRMADO},
		)
		self.assertRedirects(response, reverse('pedidos:recebidos'))
		pedido_a.refresh_from_db()
		pedido_b.refresh_from_db()
		self.assertEqual(pedido_a.status, PedidoFornecedor.Status.CONFIRMADO)
		self.assertEqual(pedido_b.status, PedidoFornecedor.Status.PENDENTE)

		response = self.client.post(
			reverse('fornecedor_pedido_status', args=[pedido_b.pk]),
			{'status': PedidoFornecedor.Status.ENVIADO},
		)
		self.assertEqual(response.status_code, 404)
		pedido_b.refresh_from_db()
		self.assertEqual(pedido_b.status, PedidoFornecedor.Status.PENDENTE)

	def test_status_geral_e_derivado_dos_status_dos_fornecedores(self):
		self.adicionar_ao_carrinho(1)
		self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		pedido = Pedido.objects.get(usuario=self.usuario)
		pedido_fornecedor = pedido.fornecedores.get()
		self.assertEqual(pedido.status, Pedido.Status.PENDENTE)

		for status in (
			PedidoFornecedor.Status.CONFIRMADO,
			PedidoFornecedor.Status.PREPARANDO,
			PedidoFornecedor.Status.ENVIADO,
			PedidoFornecedor.Status.ENTREGUE,
		):
			pedido_fornecedor.alterar_status(status)

		self.assertEqual(pedido.status, Pedido.Status.ENTREGUE)

	def test_transicoes_validas_de_status(self):
		self.adicionar_ao_carrinho(1)
		self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		pedido_fornecedor = Pedido.objects.get(usuario=self.usuario).fornecedores.get()

		for status in (
			PedidoFornecedor.Status.CONFIRMADO,
			PedidoFornecedor.Status.PREPARANDO,
			PedidoFornecedor.Status.ENVIADO,
			PedidoFornecedor.Status.ENTREGUE,
		):
			with self.subTest(status=status):
				self.assertTrue(pedido_fornecedor.alterar_status(status))
				pedido_fornecedor.refresh_from_db()
				self.assertEqual(pedido_fornecedor.status, status)

	def test_mudanca_de_status_registra_historico_e_autor(self):
		self.adicionar_ao_carrinho(1)
		self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		pedido_fornecedor = Pedido.objects.get(usuario=self.usuario).fornecedores.get()

		pedido_fornecedor.alterar_status(
			PedidoFornecedor.Status.CONFIRMADO,
			autor=self.usuario,
		)

		historico = HistoricoStatus.objects.get(pedido_fornecedor=pedido_fornecedor)
		self.assertEqual(historico.status_anterior, PedidoFornecedor.Status.PENDENTE)
		self.assertEqual(historico.status_novo, PedidoFornecedor.Status.CONFIRMADO)
		self.assertEqual(historico.autor, self.usuario)

	def test_cancelamento_e_permitido_antes_do_envio_e_e_final(self):
		self.adicionar_ao_carrinho(1)
		self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		pedido_fornecedor = Pedido.objects.get(usuario=self.usuario).fornecedores.get()
		self.produto.refresh_from_db()
		self.assertEqual(self.produto.estoque, 4)

		self.assertTrue(
			pedido_fornecedor.alterar_status(PedidoFornecedor.Status.CANCELADO)
		)
		self.produto.refresh_from_db()
		self.assertEqual(self.produto.estoque, 5)
		self.assertFalse(
			pedido_fornecedor.alterar_status(PedidoFornecedor.Status.CANCELADO)
		)
		self.produto.refresh_from_db()
		self.assertEqual(self.produto.estoque, 5)
		with self.assertRaisesMessage(ValidationError, 'de Cancelado para Confirmado'):
			pedido_fornecedor.alterar_status(PedidoFornecedor.Status.CONFIRMADO)

		pedido_fornecedor.refresh_from_db()
		self.assertEqual(pedido_fornecedor.status, PedidoFornecedor.Status.CANCELADO)

	def test_cancelar_pedido_devolve_estoque_uma_unica_vez(self):
		self.adicionar_ao_carrinho(2)
		self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		pedido = Pedido.objects.get(usuario=self.usuario)
		self.produto.refresh_from_db()
		self.assertEqual(self.produto.estoque, 3)

		self.assertTrue(pedido.cancelar())
		self.produto.refresh_from_db()
		self.assertEqual(self.produto.estoque, 5)
		self.assertFalse(pedido.cancelar())
		self.produto.refresh_from_db()
		self.assertEqual(self.produto.estoque, 5)
		self.assertEqual(pedido.status, Pedido.Status.CANCELADO)

	def test_transicoes_invalidas_e_status_final_sao_rejeitados(self):
		self.adicionar_ao_carrinho(1)
		self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		pedido_fornecedor = Pedido.objects.get(usuario=self.usuario).fornecedores.get()

		with self.assertRaisesMessage(ValidationError, 'de Pendente para Entregue'):
			pedido_fornecedor.alterar_status(PedidoFornecedor.Status.ENTREGUE)

		pedido_fornecedor.alterar_status(PedidoFornecedor.Status.CONFIRMADO)
		pedido_fornecedor.alterar_status(PedidoFornecedor.Status.PREPARANDO)
		pedido_fornecedor.alterar_status(PedidoFornecedor.Status.ENVIADO)
		pedido_fornecedor.alterar_status(PedidoFornecedor.Status.ENTREGUE)
		with self.assertRaisesMessage(ValidationError, 'de Entregue para Pendente'):
			pedido_fornecedor.alterar_status(PedidoFornecedor.Status.PENDENTE)

		pedido_fornecedor.refresh_from_db()
		self.assertEqual(pedido_fornecedor.status, PedidoFornecedor.Status.ENTREGUE)

	def test_view_retorna_erro_amigavel_para_transicao_invalida(self):
		self.adicionar_ao_carrinho(1)
		self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		pedido_fornecedor = Pedido.objects.get(usuario=self.usuario).fornecedores.get()
		pedido_fornecedor.alterar_status(PedidoFornecedor.Status.CONFIRMADO)

		self.client.logout()
		self.client.login(username='fornecedor@teste.local', password='Senha#2026')
		response = self.client.post(
			reverse('fornecedor_pedido_status', args=[pedido_fornecedor.pk]),
			{'status': PedidoFornecedor.Status.PENDENTE},
			follow=True,
		)

		self.assertContains(response, 'Não é possível alterar o status')
		self.assertContains(response, 'Etapa não permitida')
		self.assertContains(response, 'status-step')
		self.assertContains(response, 'alert-status-transition')
		pedido_fornecedor.refresh_from_db()
		self.assertEqual(pedido_fornecedor.status, PedidoFornecedor.Status.CONFIRMADO)

	def test_finalizacao_cancelada_se_estoque_mudou(self):
		self.adicionar_ao_carrinho(4)
		self.produto.estoque = 2
		self.produto.save(update_fields=['estoque', 'atualizado_em'])

		response = self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA, follow=True)

		self.assertRedirects(response, reverse('carrinho:ver'))
		self.assertContains(response, 'Estoque insuficiente')
		self.assertFalse(Pedido.objects.filter(usuario=self.usuario).exists())
		self.assertEqual(Carrinho.objects.get(usuario=self.usuario).itens.count(), 1)


class PedidoEstoqueConcorrenciaTests(TransactionTestCase):
	def setUp(self):
		self.usuarios = []
		for numero in (1, 2):
			usuario = User.objects.create_user(
				username=f'agricultor{numero}@teste.local',
				password='Senha#2026',
			)
			Perfil.objects.create(usuario=usuario)
			carrinho = Carrinho.objects.create(usuario=usuario)
			self.usuarios.append((usuario, carrinho))

		fornecedor_user = User.objects.create_user(
			username='fornecedor@concorrencia.local',
			password='Senha#2026',
		)
		Perfil.objects.create(usuario=fornecedor_user)
		fornecedor = Vendedor.objects.create(
			usuario=fornecedor_user,
			empresa='Fornecedor concorrencia',
			cnpj='12345678000608',
			endereco='Rua E',
			cidade_sede='Maceio',
			uf_sede='AL',
		)
		categoria = Categoria.objects.create(nome='Estoque', slug='estoque')
		self.produto = Produto.objects.create(
			nome='Ultimo item',
			descricao='Produto com uma unidade em estoque',
			categoria=categoria,
			fornecedor=fornecedor,
			preco=10,
			estoque=1,
		)
		for _, carrinho in self.usuarios:
			ItemCarrinho.objects.create(
				carrinho=carrinho,
				produto=self.produto,
				quantidade=1,
			)

	def test_segundo_checkout_nao_compra_estoque_ja_consumido(self):
		primeiro_usuario, _ = self.usuarios[0]
		segundo_usuario, segundo_carrinho = self.usuarios[1]

		self.client.login(
			username=primeiro_usuario.username,
			password='Senha#2026',
		)
		primeira_resposta = self.client.post(reverse('pedidos:finalizar'), CHECKOUT_DATA)
		self.assertEqual(primeira_resposta.status_code, 302)

		self.client.logout()
		self.client.login(
			username=segundo_usuario.username,
			password='Senha#2026',
		)
		segunda_resposta = self.client.post(
			reverse('pedidos:finalizar'),
			CHECKOUT_DATA,
			follow=True,
		)

		self.produto.refresh_from_db()
		self.assertContains(segunda_resposta, 'Estoque insuficiente')
		self.assertEqual(self.produto.estoque, 0)
		self.assertEqual(Pedido.objects.count(), 1)
		self.assertEqual(segundo_carrinho.itens.count(), 1)
