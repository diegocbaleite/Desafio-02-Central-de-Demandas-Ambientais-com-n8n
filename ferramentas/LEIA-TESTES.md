# Reprodução dos testes e preservação do histórico

Os scripts Python enviam dados e leem métricas; não substituem o atendimento implementado no n8n. Dependências: Python 3.10+, httpx e python-dotenv. Os auxiliares JavaScript da auditoria usaram Node.js 24 (node:sqlite). Não executar `n8n execute`: a execução precisa ocorrer no servidor, com Data tables e memória vetorial do mesmo processo.

## Regressão normal

Prepare um servidor n8n 2.42.5 e as três Data tables conforme LEIA-ME, publique os sete JSON com credenciais/referências locais e carregue os seis documentos. Use uma instalação de teste com tabelas vazias para repetir a primeira entrada das 22 demandas; não limpe as tabelas originais. Configure N8N_URL, DESAFIO02_CHAVE_WEBHOOK e N8N_API_KEY na sessão ou em .env local. O arquivo .env.example contém apenas marcadores.

```powershell
python -m pip install httpx python-dotenv
python enviar_demandas.py --saida evidencias/minha-execucao/resultado_envio.json
python ferramentas/conversar_assistente.py ferramentas/roteiros.json evidencias/minha-execucao/conversas.json
```

Antes do chat, atualize os protocolos dos roteiros com os emitidos pela sua execução. Use sessões novas. O resultado de reenvio numa tabela já preenchida será DUPLICADA, por design, e não reproduzirá 22 respostas 201. O gabarito não é entrada dos modelos.

## Auxiliar da auditoria controlada

`auditar_n8n.cjs` **só aceita http://127.0.0.1:5680**. Ele foi criado para a cópia isolada preservada localmente nesta auditoria. A pasta .auditoria-local não é entregue porque contém banco/configuração de cifragem. O auxiliar não provisiona sozinho um servidor ou credenciais e não deve apontar para a instalação original.

Para recriar o ambiente, prepare uma cópia SQLite consistente da instalação (API de backup do SQLite, inclusive conteúdo do WAL), com permissão do proprietário, e copie sua configuração de cifragem local para poder usar as credenciais copiadas. Guarde tudo fora do Git. O destino esperado do banco é `.auditoria-local/instancia/.n8n/database.sqlite`. Antes de iniciar a cópia, desative nela os workflows herdados; isso impede gatilhos de usar as tabelas/caminhos originais. Não altere o banco de origem. Alternativamente, recrie uma instância de teste com conta, credenciais e os sete IDs/referências compatíveis com os exports.

Inicie o servidor copiado com `N8N_USER_FOLDER=<projeto>/.auditoria-local/instancia`, N8N_PORT=5680, host/listen=127.0.0.1, N8N_RUNNERS_BROKER_PORT=5681, GENERIC_TIMEZONE/TZ=America/Cuiaba e N8N_CONCURRENCY_PRODUCTION_LIMIT=1. O acesso a arquivos deve permitir os seis documentos e a pasta privada de relatórios. A conta, senha e API key da cópia são locais. Não publique esses arquivos.

O comando setup cria **três tabelas de teste** a partir dos esquemas existentes, remapeia os sete workflows na cópia e cria dois wrappers temporários para invocar 02/03 via webhook protegido. O teste RAG cria um terceiro wrapper de inspeção. Esses wrappers não integram o diretório workflows/ da entrega. Nada é apagado pelo auxiliar. Para uma bateria nova, escolha um prefixo ainda não utilizado; não reutilize a saída da auditoria entregue sem antes preservar uma cópia.

```powershell
$env:AUDITORIA_TABELAS_PREFIX = 'auditoria_nova_bateria_'
# Se necessário: $env:PYTHON_AUDITORIA = 'C:/caminho/python.exe'
node ferramentas/auditar_n8n.cjs setup
node ferramentas/auditar_n8n.cjs recovery
node ferramentas/auditar_n8n.cjs concurrency
node ferramentas/auditar_n8n.cjs negatives
```

Recuperação, concorrência e negativos têm IDs exclusivos. Para as 24 originais, prepare outra família vazia de três tabelas com um prefixo novo e setup; então rode regression, providerFailure, security, rag e assistant **sequencialmente**, sem executar simultaneamente comandos que substituem nós. Os auxiliares gravam seus nomes de evidência fixos: preserve o diretório evidencias da entrega antes de repetir. Os testes de erro alteram temporariamente nós publicados **somente na cópia** e os restauram em finally. Uma interrupção forçada exige conferir/restaurar os sete JSON antes de voltar a usar o servidor.

Para reinício, aguarde não haver execução em andamento, registre início do processo, reinicie somente o servidor copiado, aguarde health/API e conclusão do init 04 e confira 17 trechos. O comando ragAfterRestart espera o registro local `.auditoria-local/reinicio.json`, com `inicio_processo` ISO do processo reiniciado. O snapshot sanitizado de retenção foi coletado por preload dentro do próprio processo, consultando GlobalConfig e gravando apenas a lista de campos documentada no LEIA-ME; não use um dump de toda a configuração, pois contém segredos.

Depois, rode report, semanticReport e finalState. O primeiro grava o Markdown normal antes da simulação semântica. finalState compara a API com os sete JSON remapeados e confirma a restauração/publicação. `validar_evidencias.cjs` confere as transcrições do conjunto fornecido e recalcula custos pelas premissas declaradas. Seus critérios textuais de roteiro foram escolhidos para esse conjunto, não são regras de negócio do assistente.

Os resultados de execução variam. Para reproduzir exatamente os números documentados, use as evidências preservadas, e não uma nova chamada não determinística ao modelo. Para uma nova máquina, o procedimento manual de importação e seleção de credenciais continua obrigatório; o ZIP não inclui acesso ao provedor nem ao n8n local.
