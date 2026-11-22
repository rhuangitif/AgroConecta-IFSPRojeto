# Teste de carga com Locust

Cada usuário simulado usa uma conta agricultora exclusiva e executa até cinco
jornadas de compra. Cada jornada abre a listagem e o detalhe do produto; na
primeira, autentica a conta, e nas seguintes reutiliza a sessão. Adiciona duas
unidades ao carrinho e finaliza o pedido.
As etapas aparecem separadamente nas estatísticas do Locust. Uma pausa de 210
segundos entre jornadas distribui as compras durante a execução de 15 minutos.
Com 20 usuários, o máximo planejado é 100 pedidos; falhas podem reduzir o total.

## Preparar servidor e dados de teste

1. Use Linux ou WSL e um banco PostgreSQL **separado da produção** chamado
   `agroconecta_loadtest`. Configure o `.env` com
   `DB_ENGINE=django.db.backends.postgresql` e as credenciais locais do banco;
   não compartilhe nem versione esse arquivo.
2. No ambiente do servidor, instale as dependências e aplique as migrações:

   ```sh
   sudo apt-get install python3-venv python3-dev build-essential default-libmysqlclient-dev libpq-dev pkg-config
   python3 -m venv ~/.venvs/agroconecta-loadtest
   source ~/.venvs/agroconecta-loadtest/bin/activate
   python -m pip install -r requirements.txt
   python manage.py migrate
   ```

3. Crie contas e produto sintéticos no banco dedicado:

   ```sh
   python manage.py shell < loadtest/seed_test_data.py
   ```

   O script recusa qualquer banco que não seja PostgreSQL chamado
   `agroconecta_loadtest`. Ele cria 20 contas exclusivas, grava as credenciais
   locais em `loadtest\users.csv` (ignorado pelo Git), esvazia os carrinhos dessas
   contas, imprime o ID do produto e repõe o estoque sintético em 500 unidades.
   Não use contas reais. Para montar manualmente o CSV, use
   `loadtest\users.exemplo.csv` como modelo e preencha as senhas apenas no
   arquivo local `users.csv`.
4. Inicie Gunicorn em Linux ou WSL, preservando logs distintos por execução:

   ```sh
   mkdir -p loadtest/logs
   RUN_ID=$(date +%Y%m%d_%H%M%S)
   gunicorn setup.wsgi:application --workers 4 --bind 127.0.0.1:8000 --access-logfile "loadtest/logs/gunicorn-access-$RUN_ID.log" --error-logfile "loadtest/logs/gunicorn-error-$RUN_ID.log" --capture-output
   ```

   Mantenha o servidor ativo durante a carga. Em outro processo ou máquina,
   configure o cliente Locust para alcançar o endereço do Gunicorn. Se a carga
   vier de outra máquina, ajuste bind e rede do servidor.
5. No ambiente cliente, instale o Locust:

   ```powershell
   python -m pip install "locust>=2.32,<3"
   ```

## Executar 15 minutos com 20 usuários

No PowerShell, na raiz do projeto:

```powershell
$env:LOADTEST_PRODUCT_ID = "123"
$runId = Get-Date -Format "yyyyMMdd_HHmmss"
python -m locust -f loadtest\locustfile.py --headless --host http://127.0.0.1:8000 --users 20 --spawn-rate 2 --run-time 15m --csv "loadtest\resultados_$runId" --html "loadtest\relatorio_$runId.html"
```

Substitua `123` pelo ID impresso pelo script de dados. Reexecute o script antes
de cada rodada para repor o estoque, esvaziar os carrinhos e gerar senhas novas.
Os nomes com data/hora preservam relatórios e logs
anteriores. O Locust grava o HTML e CSVs de estatísticas, falhas, exceções e
histórico em `loadtest\`.

Se uma execução for interrompida após adicionar itens, limpe os carrinhos dessas
contas antes de repetir. Reponha o estoque consumido entre medições. Os pedidos
de teste permanecem no banco e podem ser removidos ou restaurados conforme o
procedimento de limpeza do ambiente de teste.

## Registrar as medições reais

Ao terminar, preserve `loadtest\relatorio_<data-hora>.html`, os arquivos
`loadtest\resultados_<data-hora>_*.csv` e os logs de acesso/erro do Gunicorn.
No HTML e em `_stats.csv`, registre o número real de pedidos finalizados, falhas, tempo médio
e percentil 95 (P95). A meta é pelo menos 100 finalizações sem erro; não infira
nem arredonde resultados ausentes. Para cada etapa relevante, registre também:

- **Tempo médio**: coluna `Average Response Time`.
- **Percentil 95 (P95)**: coluna `95%`.
- **Taxa de erro**: `Failures / Requests * 100`, usando as colunas `Failures` e
  `Request Count`. Também confira `Failure %` quando disponível.

Registre junto com os valores a data/hora, URL/ambiente, versão do código,
sistema, processador, memória e versões de Python, Django, PostgreSQL, Gunicorn
e Locust, além dos usuários e taxa de inicialização. Os resultados dependem dos
dados e do ambiente; este projeto não inclui medições pré-calculadas. Mantenha
artefatos e logs locais e não os versione.
