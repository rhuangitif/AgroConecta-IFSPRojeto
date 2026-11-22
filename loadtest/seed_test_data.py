import csv
import os
import secrets
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'setup.settings')

import django

django.setup()

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection

from carrinho.models import Carrinho
from contas.models import Perfil
from produtos.models import Categoria, Produto
from vendedores.models import Vendedor


if connection.vendor != 'postgresql' or connection.settings_dict['NAME'] != 'agroconecta_loadtest':
	raise RuntimeError(
		'Os dados sintéticos só podem ser criados no banco PostgreSQL '
		'agroconecta_loadtest.'
	)

Usuario = get_user_model()
fornecedor_user, _ = Usuario.objects.get_or_create(
	username='carga-fornecedor@example.test',
	defaults={
		'email': 'carga-fornecedor@example.test',
		'first_name': 'Fornecedor de teste',
		'is_active': True,
	},
)
fornecedor_user.is_active = True
fornecedor_user.save(update_fields=['is_active'])
fornecedor, _ = Vendedor.objects.get_or_create(
	usuario=fornecedor_user,
	defaults={
		'empresa': 'Fornecedor sintético de teste',
		'cnpj': '12345678000195',
		'ativo': True,
	},
)
fornecedor.ativo = True
fornecedor.save(update_fields=['ativo'])

categoria, _ = Categoria.objects.get_or_create(
	nome='Categoria de carga sintética',
	defaults={'descricao': 'Dados descartáveis para teste de carga.'},
)
produto, _ = Produto.objects.get_or_create(
	nome='Produto sintético para teste de carga',
	fornecedor=fornecedor,
	defaults={
		'categoria': categoria,
		'descricao': 'Produto descartável exclusivo para teste de carga.',
		'preco': '10.00',
		'estoque': '500.000',
		'unidade_medida': 'un',
		'ativo': True,
	},
)
produto.estoque = '500.000'
produto.ativo = True
produto.save(update_fields=['estoque', 'ativo', 'atualizado_em'])

arquivo_contas = Path(settings.BASE_DIR) / 'loadtest' / 'users.csv'
with arquivo_contas.open('w', encoding='utf-8', newline='') as arquivo:
	escritor = csv.DictWriter(arquivo, fieldnames=['username', 'password'])
	escritor.writeheader()
	for numero in range(1, 21):
		username = f'carga-agricultor-{numero:02d}@example.test'
		password = secrets.token_urlsafe(24)
		usuario, _ = Usuario.objects.get_or_create(
			username=username,
			defaults={
				'email': username,
				'first_name': f'Agricultor de teste {numero:02d}',
				'is_active': True,
			},
		)
		usuario.email = username
		usuario.is_active = True
		usuario.set_password(password)
		usuario.save(update_fields=['email', 'is_active', 'password'])
		Perfil.objects.get_or_create(usuario=usuario)
		Carrinho.objects.filter(usuario=usuario).delete()
		escritor.writerow({'username': username, 'password': password})

print(f'Banco: {settings.DATABASES["default"]["NAME"]}')
print(f'Contas sintéticas: 20; CSV: {arquivo_contas}')
print(f'Produto: {produto.pk}; estoque reposto: {produto.estoque}')
