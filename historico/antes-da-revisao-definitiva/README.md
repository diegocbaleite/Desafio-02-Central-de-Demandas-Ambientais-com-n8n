# Central de Demandas Ambientais com n8n

Central de atendimento ambiental que recebe demandas, classifica os pedidos com inteligência artificial, registra protocolos e encaminha casos sensíveis para uma equipe humana. O projeto reúne **sete workflows no n8n**, um assistente com memória e base de conhecimento e um relatório diário com indicadores calculados por código.

Desenvolvido por **Diego Assunção Leite** para o **Desafio 02 do módulo Agentes Inteligentes**, no curso FIC_DEV da SECITECI / Escola Técnica Estadual de Cuiabá.

**Simulação acadêmica com dados fictícios.** Os documentos e fluxos representam procedimentos simplificados e não reproduzem normas nem rotinas oficiais da SEMA-MT.

## Documentação

- [LEIA-ME completo](LEIA-ME.md): configuração, importação, decisões técnicas, análise dos resultados e respostas às cinco perguntas obrigatórias do desafio.
- [Guia didático](GUIA-DIDATICO.md): explicação dos nós, prompts e códigos de cada workflow.
- [Conversas do assistente](conversas.md): seis roteiros com ferramentas acionadas, tempos e tokens por turno.
- [Resultados dos 24 envios](resultado_envio.json): respostas HTTP e conferência com o gabarito.
- [Relatório diário](relatorio-2026-12-02.md): indicadores do período e casos encaminhados.
- [Evidências](evidencias/): capturas de tela, métricas e registros dos testes.

## Auditoria final local

Regressão após as correções: **24/24 conforme o gabarito**, 22 válidas, uma duplicada e uma inválida; quatro urgências e oito escalonamentos confirmados. Dez cenários do revisor passaram. Seis roteiros do assistente e testes de isolamento, privacidade, reinício, falha parcial e fidelidade do relatório foram executados no servidor n8n 2.42.5, em cópia isolada. Consumo das 22 novas demandas: **64.488 tokens**, média de **4,88 s**. O histórico abaixo permanece preservado.

- [Auditoria e nota justificada](AUDITORIA-FINAL.md).
- [Matriz de requisitos](MATRIZ-AVALIACAO.md).
- [Roteiro de apresentação e 20 perguntas](ROTEIRO-APRESENTACAO.md).
- [Novos resultados](evidencias/regressao-final/resultado_envio.json), [métricas](evidencias/regressao-final/metricas.json) e [relatório](evidencias/regressao-final/relatorio-2026-12-02.md).
- [Preços, custos e premissas](evidencias/custos-verificados.json), [retenção observada](evidencias/configuracao-retencao.json) e [capturas manuais](evidencias/CAPTURAS-COMPLEMENTARES.md).

Os sete JSON finais estão em workflows/. As três tabelas de produção continuam demandas, escalonamentos e falhas. A cópia de teste usou tabelas próprias e wrappers temporários excluídos dos workflows finais. A instância original foi preservada; os arquivos corrigidos precisam ser importados/publicados nela para substituir a versão anterior. Não houve commit nem push nesta auditoria.

## Funcionalidades

- Recepção por webhook protegido pelo cabeçalho `X-Chave-Central`.
- Validação antes das chamadas ao modelo e deduplicação pelo `id_externo`.
- Classificação com JSON Schema estrito, extração de informações e registro de tokens.
- Geração da resposta com revisão por modelo e conferências determinísticas.
- Encaminhamento obrigatório de urgências e defesas de auto de infração para atendimento humano.
- Assistente com memória, recuperação de documentos e consulta de protocolo por uma lista restrita de campos, sem nome, contato ou texto da demanda.
- Relatório diário às **18h**, no fuso `America/Cuiaba`, com números calculados em nós Code.
- Tratamento de falhas com novas tentativas nos nós de IA e registro em Data table.

## Arquitetura

```mermaid
flowchart TD
    A[Portal de demandas] --> B[01 Recepção e validação]
    B -->|Demanda nova| C[Classificação com IA e regras fixas]
    B -->|Demanda existente| Q[Verificar necessidade e fila humana]
    C --> D[Resposta e revisão]
    D --> E[(Data table de demandas)]
    E --> Q
    Q -->|Fila ausente e necessária| G[02 Escalonamento humano]
    Q -->|Fila existente ou dispensada| F[Resposta ao portal]
    G --> CONF[Confirmar fila e atualizar demanda]
    CONF --> F
    H[04 Ingestão de documentos] --> I[(Base vetorial)]
    J[Cidadão no chat] --> K[05 Assistente com memória]
    K --> I
    K --> L[03 Consulta de protocolo]
    L --> E
    L --> M[(Data table de escalonamentos)]
    K --> G
    G --> M
    E --> N[06 Relatório diário]
    M --> N
    O[07 Tratamento de falhas] --> P[(Data table de falhas)]
    P --> N
```

O workflow de falhas é configurado como **Error workflow** nos outros seis. A recepção e o assistente utilizam o mesmo sub-workflow de escalonamento para registrar os encaminhamentos na fila humana.

## Workflows

| Workflow | Responsabilidade |
| --- | --- |
| [01 Recepção de demandas](workflows/01-recepcao-demandas.json) | Validar, deduplicar, classificar, gerar e revisar a resposta, registrar e responder ao portal. |
| [02 Escalonamento humano](workflows/02-escalonamento-humano.json) | Registrar o atendimento humano e devolver protocolo e prazo. |
| [03 Consulta de protocolo](workflows/03-consulta-protocolo.json) | Consultar situação, setor e datas sem devolver dados pessoais. |
| [04 Ingestão da base](workflows/04-ingestao-base-conhecimento.json) | Carregar os seis documentos na base vetorial e permitir a recarga após reinício. |
| [05 Assistente da Central](workflows/05-assistente-central.json) | Atender pelo chat com memória, base de conhecimento e ferramentas. |
| [06 Relatório diário](workflows/06-relatorio-diario.json) | Calcular indicadores e gravar o relatório em Markdown. |
| [07 Tratamento de falhas](workflows/07-tratamento-falhas.json) | Registrar workflow, nó, mensagem, execução e horário de cada falha. |

## Tecnologias

- **n8n 2.42.5** e **Node.js 24**, conforme o ambiente utilizado no projeto.
- **OpenAI**, com o modelo `gpt-5.6-luna` configurado no ambiente do curso e embeddings `text-embedding-3-small`.
- **JavaScript** nos nós Code para regras de negócio, conferências e indicadores.
- **Python 3.10 ou superior**, com `httpx` e `python-dotenv`, para os scripts de geração e teste.
- **Data tables**, **Simple Vector Store** e **Simple Memory** para registros, documentos e contexto das conversas.

## Como executar

### Preparar o ambiente

Clone o repositório e instale as dependências. Os comandos abaixo usam **PowerShell no Windows**.

```powershell
git clone https://github.com/diegocbaleite/Desafio-02-Central-de-Demandas-Ambientais-com-n8n.git
cd Desafio-02-Central-de-Demandas-Ambientais-com-n8n
python -m pip install httpx python-dotenv
npm install -g n8n@2.42.5
```

Inicie o n8n em um terminal e mantenha o servidor em execução:

```powershell
$env:GENERIC_TIMEZONE = "America/Cuiaba"
$env:TZ = "America/Cuiaba"
$env:N8N_CONCURRENCY_PRODUCTION_LIMIT = "1"
n8n start
```

Acesse a interface em `http://localhost:5678` e configure o projeto:

1. Crie as Data tables `demandas`, `escalonamentos` e `falhas`, com as colunas descritas no [LEIA-ME](LEIA-ME.md).
2. Crie as credenciais **OpenAI (curso)** e **Chave da Central (Desafio 02)**. A segunda deve ser do tipo Header Auth, com o cabeçalho `X-Chave-Central`.
3. Copie os arquivos de [documentos/](documentos/) para `~/.n8n-files/desafio02/documentos/` e crie a pasta `~/.n8n-files/desafio02/relatorios/`.
4. Importe e publique os workflows nesta ordem: **07 → 02 → 03 → 04 → 01 → 05 → 06**.
5. Selecione as credenciais, ajuste as referências entre workflows e configure o 07 como Error workflow dos workflows 01 a 06.
6. Ajuste os caminhos absolutos dos workflows 04 e 06 para sua máquina e execute a ingestão da base antes de usar o assistente.

O [LEIA-ME](LEIA-ME.md) detalha as configurações de cada etapa e os caminhos dos nós que precisam de ajuste.

### Enviar demandas e testar o assistente

Em outro terminal, dentro da pasta do projeto, defina as variáveis de ambiente da sessão. Use no webhook a mesma chave cadastrada na credencial Header Auth.

```powershell
$env:N8N_URL = "http://127.0.0.1:5678"
$env:DESAFIO02_CHAVE_WEBHOOK = "<sua-chave-do-webhook>"
$env:N8N_API_KEY = "<sua-chave-da-api-do-n8n>"

python enviar_demandas.py --saida evidencias/minha-execucao/resultado_envio.json
python ferramentas/conversar_assistente.py ferramentas/roteiros.json saida-chat.json
```

As variáveis definidas no terminal são lidas pelos scripts. A chave da API do n8n é usada pelo script de conversa para consultar as execuções e registrar as métricas. A convenção de carregamento do `.env` na estrutura original do curso está descrita no [LEIA-ME](LEIA-ME.md).

Antes de executar os roteiros de conversa, substitua em `ferramentas/roteiros.json` os protocolos da execução original pelos emitidos no seu teste.

Para reproduzir a primeira bateria completa, utilize uma instalação de teste com as Data tables vazias. Demandas cujo `id_externo` já existe serão reconhecidas como duplicadas. Sem --saida, o script grava em `dados/resultado_envio.json`; escolha uma saída nova para preservar o histórico.

O chat hospedado fica disponível em `http://localhost:5678/webhook/desafio02-assistente-central/chat`, com o workflow publicado e o servidor em execução.

Para gerar o relatório sob demanda:

```powershell
Invoke-RestMethod -Method Post `
    -Uri "$env:N8N_URL/webhook/desafio02-relatorio" `
    -Headers @{ "X-Chave-Central" = $env:DESAFIO02_CHAVE_WEBHOOK }
```

## Resultados registrados

Na execução oficial de **2 de dezembro de 2026**, os [24 envios](resultado_envio.json) apresentaram o seguinte resultado:

| Indicador | Resultado |
| --- | ---: |
| Envios de acordo com o gabarito | 24 de 24 |
| Demandas válidas registradas com HTTP 201 | 22 |
| Reenvio reconhecido como duplicado com HTTP 200 | 1 |
| Demanda inválida recusada com HTTP 422 | 1 |
| Demandas encaminhadas à equipe humana | 8 |
| Respostas retidas na execução oficial | 0 |
| Tokens nas 22 demandas válidas | 64.379 |
| Duração média por demanda válida | 5,16 s |
| Roteiros obrigatórios do assistente | 6, com 9 turnos |

As métricas de recepção estão em [metricas-recepcao-execucao-oficial.json](evidencias/metricas-recepcao-execucao-oficial.json). Os tokens das demandas vêm do campo `usage` do provedor; os tokens das conversas são estimativas do n8n, conforme identificado em [conversas.md](conversas.md).

O [relatório entregue](relatorio-2026-12-02.md) inclui também a demanda de teste de falha recuperada, totalizando **23 registros** e **67.194 tokens**. A fila humana reúne os oito encaminhamentos da recepção e um do assistente.

## Evidências

![Execução do workflow de recepção de demandas no n8n](evidencias/02-execucao-recepcao.png)

- [Lista de execuções](evidencias/01-lista-executions.png).
- [Tabela com a falha provocada](evidencias/03-tabela-falhas.png).
- [Teste de falha e reenvio seguro](evidencias/teste-falha-provocada.json).
- [Teste de recarga da base após reinício](evidencias/teste-reinicio-recarga-base.json).
- [Registros da primeira execução e correção do revisor](evidencias/execucao-1-antes-da-correcao/).

## Segurança e limites

As chaves ficam nas credenciais do n8n ou no ambiente local. O `.gitignore` exclui o `.env`; os workflows exportados referenciam credenciais apenas pelo nome. Não publique chaves de API nem arquivos locais com segredos.

O sistema usa regras fixas para encaminhar urgências e defesas de auto de infração, confere a resposta antes do envio e restringe os campos devolvidos pela consulta de protocolo. As decisões administrativas permanecem com a equipe humana.

A base vetorial e a memória das conversas ficam na memória do processo. A ingestão recarrega os documentos após o reinício, mas o histórico das conversas se perde. O reenvio recupera escalonamento pendente sem repetir IA. O limite nativo de produção 1 serializa os webhooks em uma instância regular; chamadas manuais/internas paralelas e várias instâncias continuam sem unicidade atômica em chave de negócio. Esses limites e os prazos de retenção dos dados estão detalhados no [LEIA-ME](LEIA-ME.md).
