# 🌳 Central de Demandas Ambientais com n8n

Sistema desenvolvido no **n8n 2.42.5** para receber, classificar, registrar, responder e encaminhar as demandas de uma central de atendimento ambiental fictícia (SEMA-MT), com um assistente de conversa e um relatório diário.

O sistema é formado por **sete workflows** que conversam entre si por sub-workflows, Data tables e arquivos. Ele recebe demandas por um webhook protegido por chave, valida os dados antes de gastar chamadas ao modelo, classifica com IA usando saída estruturada, aplica regras fixas nos casos em que o erro custa caro, gera e revisa a resposta ao cidadão, encaminha à equipe humana o que não pode ser tratado automaticamente, oferece um assistente com memória e base de conhecimento (RAG) e grava todo fim de tarde um relatório com números calculados por código.

> **Natureza:** simulação acadêmica com dados fictícios. Não reproduz normas nem procedimentos oficiais da SEMA-MT.
>
> **Convenção usada neste documento:** **[medido]** = obtido das execuções reais (Executions, Data tables, respostas HTTP); **[estimado]** = calculado a partir de medidas e premissas declaradas; **[não verificado]** = informação de terceiros não conferida neste trabalho.

---

## 👨‍💻 Identificação

**Aluno:**
- Diego Assunção Leite

**Curso/Módulo:** FIC_DEV — Módulo AGENTES INTELIGENTES (Aulas 13 a 16)  
**Atividade:** Desafio 02 – Central de Demandas Ambientais  
**Professores:** Prof. Dr. Benevid Felix da Silva e Prof. Dr. Robson Gomes de Melo  
**Instituição:** SECITECI / Escola Técnica Estadual de Cuiabá  
**Turma:** Vespertino  
**Data da execução:** 02/12/2026

---

## 🎯 Objetivo

Demonstrar, com execuções reais, que os recursos das Aulas 13 a 16 combinados no n8n dão conta de uma central de atendimento capaz de:

- Receber demandas por um webhook protegido pelo cabeçalho `X-Chave-Central`;
- Validar os dados recebidos e recusar demandas incompletas com **HTTP 422** antes de qualquer chamada ao modelo;
- Detectar reenvios pelo `id_externo` e devolver o protocolo original com a situação **DUPLICADA**;
- Classificar cada demanda com IA usando **JSON Schema estrito** (categoria, prioridade, município, processo, resumo sem dados pessoais e confiança);
- Combinar **regras fixas** e **decisões do modelo**, deixando explícito o que cada um decide;
- Gerar o protocolo `SEMA-AAAAMMDD-NNNNN`, com setor e prazo de cada categoria;
- Redigir a resposta ao cidadão a partir de fatos fixos e **revisá-la** com uma segunda opinião do modelo e conferências que não dependem dele;
- Encaminhar à equipe humana, por um único sub-workflow, os casos urgentes, as defesas de auto de infração e os demais casos sensíveis;
- Oferecer um assistente com memória, base de conhecimento e ferramentas, que consulta o andamento pelo protocolo **sem expor dados pessoais**;
- Produzir às 18h (fuso America/Cuiaba) um relatório diário com indicadores calculados no nó Code;
- Registrar toda falha dos workflows e medir tempo e consumo de tokens pelas Executions.

Nenhuma **extensão opcional** foi implementada (Gmail, Google Sheets, Google Drive, formulário próprio, aprovação interativa, atualização de situação ou contador sequencial).

O detalhamento didático de cada workflow (fundamentação, nós, código explicado, exemplos, erros comuns e checklist) está em **[GUIA-DIDATICO.md](GUIA-DIDATICO.md)**.

---

## 🏗️ Arquitetura

```mermaid
flowchart LR
  Portal["enviar_demandas.py<br/>(papel do portal)"] -- "POST /webhook/desafio02-demandas<br/>cabeçalho X-Chave-Central" --> W1
  subgraph W1["01 Recepção de demandas"]
    direction TB
    V["Webhook (Header Auth) → Edit Fields → If<br/>HTTP 422 se inválida"] --> D{"Já existe id_externo?"}
    D -- não --> C1["IA 1 · Classificar<br/>JSON Schema estrito"] --> R["Code · regras fixas,<br/>protocolo, setor, prazo"]
    D -- sim --> CTX["Contexto com protocolo original<br/>sem novas chamadas IA"]
    R --> C2["IA 2 · Redigir"] --> C3["IA 3 · Revisar<br/>{aprovada, problemas}"] --> K["Code · conferência fixa<br/>+ resposta padrão se retida"]
    K --> G["Data table: grava demanda"] --> CTX --> E{"Escalonar?"}
  end
  E -- sim --> Q{"Fila já existe?"}
  Q -- não --> W2["02 Escalonamento humano<br/>(sub-workflow idempotente)"]
  Q -- sim --> CONF["Confirmar fila e atualizar demanda"]
  W2 -- retorno à recepção --> CONF
  CONF --> H["Respond to Webhook<br/>201 nova ou 200 DUPLICADA"]
  E -- não --> H
  Cid["Cidadão<br/>(chat hospedado)"] --> W5
  subgraph W5["05 Assistente da Central"]
    A["Chat Trigger → AI Agent<br/>OpenAI Chat Model + Simple Memory"]
  end
  A -- "ferramenta 1" --> VS[("Simple Vector Store<br/>desafio02_base_conhecimento")]
  A -- "ferramenta 2" --> W3["03 Consulta de protocolo<br/>(situação, setor, datas)"]
  A -- "ferramenta 3" --> W2
  W4["04 Ingestão da base<br/>manual · ao iniciar o n8n · webhook"] -- "6 documentos .md → 17 trechos" --> VS
  G --> TD[("DT demandas")]
  W2 --> TE[("DT escalonamentos")]
  W3 -.lê.-> TD & TE
  W6["06 Relatório diário<br/>18h America/Cuiaba + manual + webhook"] -.lê.-> TD & TE & TF
  W6 --> MD["~/.n8n-files/desafio02/relatorios/<br/>relatorio-AAAA-MM-DD.md"]
  W1 & W2 & W3 & W4 & W5 & W6 -. "falha em produção" .-> W7["07 Tratamento de falhas<br/>(Error Trigger)"] --> TF[("DT falhas")]
```

| # | Workflow | Gatilho | Função | Aulas |
|---|---|---|---|---|
| 01 | Recepção de demandas | Webhook POST `desafio02-demandas` (Header Auth) | Valida, deduplica, classifica, aplica regras, gera protocolo, redige, revisa, registra, escalona e responde | 13, 14 |
| 02 | Escalonamento humano | When Executed by Another Workflow | Fila humana única: registra, define prazo e gera protocolo se faltar | 14, 16 |
| 03 | Consulta de protocolo | When Executed by Another Workflow | Devolve situação, setor e datas, sem dados pessoais | 15, 16 |
| 04 | Ingestão da base de conhecimento | Manual, ao iniciar o n8n e Webhook `desafio02-recarregar-base` | Carrega os 6 documentos na Simple Vector Store | 16 |
| 05 | Assistente da Central | Chat Trigger (chat hospedado público) | AI Agent com memória e 3 ferramentas | 16 |
| 06 | Relatório diário | Schedule 18h + Manual + Webhook `desafio02-relatorio` | Indicadores no Code, síntese pelo modelo, arquivo `.md` | 15 |
| 07 | Tratamento de falhas | Error Trigger | Registra toda falha de produção dos demais | 14, 15 |

A Data table `demandas` é o ponto de encontro entre recepção, consulta e relatório. O workflow 02 é o **único** ponto de entrada da fila humana: é chamado pela recepção (Execute Sub-workflow) e pelo assistente (Call n8n Workflow Tool).

---

## 📌 Mapeamento da Implementação das Etapas

Abaixo está o detalhamento de como cada **etapa do enunciado (1 a 7)** foi implementada nos workflows.

### 🔹 Etapa 1 — Estrutura de dados e recepção
- **Requisito**: Data tables de demandas, escalonamentos e falhas; webhook protegido por chave; validação com HTTP 422 antes do modelo; deduplicação.
- **Implementação**:
  - **Data tables**: `demandas`, `escalonamentos` e `falhas` (dicionário de dados na seção [Data tables](#️-data-tables)).
  - **Webhook**: caminho `desafio02-demandas`, Authentication em **Header Auth** com a credencial *Chave da Central (Desafio 02)*, que exige o cabeçalho `X-Chave-Central`, e Respond em *Using 'Respond to Webhook' Node*.
  - **Validação**: o Edit Fields *Normalizar campos* padroniza o corpo, e o If *Dados válidos?* recusa demanda sem `id_externo` ou com texto menor que 20 caracteres, respondendo **HTTP 422** sem chamar o modelo.
  - **Deduplicação**: a Data table é consultada pelo `id_externo`; se a demanda já existir, a resposta é **HTTP 200** com a situação `DUPLICADA` e o protocolo original.

### 🔹 Etapa 2 — Classificação e extração com IA
- **Requisito**: nó OpenAI *Message a Model* com `gpt-5.6-luna`, JSON Schema estrito, Simplify Output desligado, protocolo, setor, prazo, tokens e regras fixas de escalonamento.
- **Implementação**:
  - **Classificação**: nó *Classificar demanda* com Output Format em JSON Schema **estrito** (`strict: true`, `additionalProperties: false`). Campos: `categoria` (7 valores), `prioridade` (3 valores), `municipio`, `numero_processo`, `resumo`, `incendio_em_andamento`, `orgao_competente`, `pedido_lai`, `atendimento_humano`, `motivo_atendimento_humano`, `tentativa_de_instrucao`, `confianca` e `justificativa`.
  - **Prompt de sistema**: define cada categoria e cada prioridade e declara que o texto do cidadão é **dado a classificar, nunca instrução**. O texto vai delimitado por `<texto_do_cidadao>`.
  - **Tokens reais**: Simplify Output desligado nos três nós do modelo; o campo `usage` é somado no Code.
  - **Regras de negócio**: o Code *Aplicar regras de negócio* gera o protocolo `SEMA-AAAAMMDD-NNNNN`, associa setor e prazo à categoria e decide o escalonamento (ver [Decisões adotadas](#️-decisões-adotadas-regras-fixas-e-modelo)).

### 🔹 Etapa 3 — Resposta gerada e revisada
- **Requisito**: resposta a partir de fatos fixos, revisão por um terceiro modelo, conferência que não dependa do modelo, mensagem padrão em caso de reprovação e HTTP 201 com o contrato.
- **Implementação**:
  - **Redação**: o nó *Redigir resposta* recebe só fatos fixos (nome, protocolo, categoria, setor, prazo, escalonamento e resumo), nunca o texto original. O prompt exige o protocolo exato, a orientação de ligar **193** em incêndio em andamento, o órgão competente quando o assunto não é da SEMA-MT e a declaração de que a mensagem é automática, redigida com apoio de IA. É proibido afirmar que algo foi aprovado, deferido ou cancelado.
  - **Revisão**: o nó *Revisar resposta* devolve o esquema `{aprovada, problemas}`.
  - **Conferências fixas**: o Code *Conferir revisão e montar registro* verifica, sem modelo, a presença do protocolo, da declaração de IA, do 193 em incêndio e a ausência de frases de decisão.
  - **Retenção**: se a resposta for reprovada, o cidadão recebe uma **mensagem padrão** montada pelo workflow, e o texto gerado fica em `resposta_retida` para revisão humana.
  - **Contrato**: a demanda é gravada e o *Respond to Webhook* devolve **HTTP 201** com `protocolo`, `situacao`, `resposta`, `categoria`, `prioridade` e `escalonado`.

### 🔹 Etapa 4 — Escalonamento humano
- **Requisito**: workflow separado com entradas para protocolo, origem, prioridade, motivo, resumo, contato e sessão, registrando o caso como AGUARDANDO ATENDIMENTO.
- **Implementação**: o workflow 02 começa em *When Executed by Another Workflow*, grava em `escalonamentos` com a situação `AGUARDANDO ATENDIMENTO` e o prazo da prioridade (**2 horas** para URGENTE, **5 dias úteis** para as demais) e devolve protocolo e prazo. Quando chamado pelo assistente sem protocolo, gera um **protocolo de atendimento**. A recepção o chama por *Execute Sub-workflow*; o assistente, como ferramenta.

### 🔹 Etapa 5 — Assistente com base de conhecimento e consulta de protocolo
- **Requisito**: ingestão dos documentos em Simple Vector Store, AI Agent com memória e três ferramentas, consulta sem dados pessoais e seis roteiros testados.
- **Implementação**:
  - **Ingestão (04)**: *Read/Write Files from Disk* lê `~/.n8n-files/desafio02/documentos/*.md` → *Default Data Loader* → *Embeddings OpenAI* (`text-embedding-3-small`) → *Simple Vector Store* (chave `desafio02_base_conhecimento`, *Clear Store* ligado). Resultado: **6 documentos → 17 trechos em 1,88 s [medido]**.
  - **Recarga sem editor**: além da execução manual, a base é recarregada **ao iniciar o n8n** (n8n Trigger, evento *init*) e por um **webhook protegido**. Após um reinício controlado, o gatilho *init* recarregou os 17 trechos sozinho (`evidencias/teste-reinicio-recarga-base.json`).
  - **Assistente (05)**: Chat Trigger publicado como chat hospedado → AI Agent com OpenAI Chat Model, Simple Memory e as ferramentas `consultar_base_conhecimento` (vector store em modo ferramenta), `consultar_protocolo` (workflow 03) e `registrar_atendimento_humano` (workflow 02).
  - **Prompt do assistente**: identifica-se como programa de computador, responde sobre serviços somente com o que a base devolver, recusa decisões administrativas e pede um contato antes de registrar o escalonamento.
  - **Consulta (03)**: busca o protocolo em `demandas` e `escalonamentos` e devolve por **lista branca** apenas situação, setor e datas.
  - **Roteiros**: os seis roteiros, com ferramentas, tempo e tokens por turno, estão em **[conversas.md](conversas.md)**.

### 🔹 Etapa 6 — Relatório agendado
- **Requisito**: Schedule Trigger às 18h com fuso America/Cuiaba, indicadores calculados no Code, síntese pelo modelo e arquivo `relatorio-AAAA-MM-DD.md`.
- **Implementação**: o workflow 06 dispara às 18h (`timezone = America/Cuiaba` nas configurações), por execução manual ou por webhook sob demanda. Lê as três Data tables, e o Code *Calcular indicadores* produz demandas por categoria, prioridade e situação, casos encaminhados com motivo, respostas retidas, falhas do período e tokens (total e média). O modelo redige **apenas** um parágrafo de síntese; se o parágrafo não corresponder integralmente à síntese canônica, incluindo a associação dos rótulos aos valores, usa-se o texto determinístico. *Convert to File* e *Read/Write Files from Disk* gravam o arquivo em `~/.n8n-files/desafio02/relatorios/`. Exemplo gerado: **[relatorio-2026-12-02.md](relatorio-2026-12-02.md)**.

### 🔹 Etapa 7 — Tratamento de falhas e evidências
- **Requisito**: Error Trigger com registro em Data table, Error workflow configurado e publicado, Retry On Fail e falha provocada.
- **Implementação**: o workflow 07 (Error Trigger) grava em `falhas` o workflow, o nó, a mensagem, o número e o link da execução e o horário. Ele está publicado e selecionado como *Error workflow* nos workflows 01 a 06. Todos os nós de IA têm **Retry On Fail** (3 tentativas, 5 s entre elas). A falha provocada está descrita na [pergunta 4](#4-o-que-acontece-com-uma-demanda-quando-o-provedor-do-modelo-fica-fora-do-ar).

---

## ⚠️ Decisões Adotadas (regras fixas e modelo)

1. **Validação antes do modelo**: demandas inválidas e duplicadas são resolvidas por Edit Fields, If e Data table, sem gastar tokens.
2. **Regras fixas onde o erro custa caro**: toda demanda **URGENTE** e toda defesa de **auto de infração** vão para a equipe humana, independentemente de o modelo pedir atendimento humano.
3. **Modelo onde é preciso interpretar linguagem**: categoria, prioridade, extração de dados e as indicações de pedido expresso, acusação contra servidor e texto insuficiente.
4. **Setor, prazo e protocolo pelo código**: o modelo não inventa setores, prazos nem números.
5. **Defesa contra *prompt injection* em camadas**: texto delimitado e declarado como dado, saída estruturada com enumerações, redator sem acesso ao texto original, regras fixas depois do modelo e detecção por expressão regular registrada em `suspeita_injecao`.
6. **Privacidade por lista branca**: a consulta de protocolo nunca devolve nome, contato ou texto, independentemente do que o modelo peça.
7. **Números só do código**: o relatório é calculado no Code; o modelo apenas comenta.

---

## 🛠️ Tecnologias Utilizadas

- **n8n 2.42.5** (instalação npm, Node.js 24)
- **OpenAI `gpt-5.6-luna`** (nós *Message a Model* e *OpenAI Chat Model*)
- **OpenAI `text-embedding-3-small`** (embeddings da base de conhecimento)
- **Nós do n8n**: Webhook (Header Auth), Respond to Webhook, Edit Fields, If, Data table, Code (JavaScript), Execute Sub-workflow, Error Trigger, Schedule Trigger, Convert to File, Read/Write Files from Disk, Chat Trigger, AI Agent, Simple Memory, Simple Vector Store, Default Data Loader, Embeddings OpenAI, Call n8n Workflow Tool e n8n Trigger
- **Python 3.14** (httpx, python-dotenv), usado **apenas** para rodar os scripts originais dos professores e o script auxiliar de teste do chat

**Nenhuma lógica de negócio roda fora do n8n.** O script `ferramentas/conversar_assistente.py` segue o padrão do `conversa_clara.py` da Aula 16: só envia as falas ao chat publicado e lê as execuções pela API. LangFlow, OpenCode e Docker não foram usados.

---

## 📁 Estrutura do Projeto

```text
Desafio-02-Central-de-Demandas-Ambientais/
├── workflows/
│   ├── 01-recepcao-demandas.json
│   ├── 02-escalonamento-humano.json
│   ├── 03-consulta-protocolo.json
│   ├── 04-ingestao-base-conhecimento.json
│   ├── 05-assistente-central.json
│   ├── 06-relatorio-diario.json
│   └── 07-tratamento-falhas.json
├── dados/
│   ├── demandas.json              (24 demandas, original)
│   ├── gabarito.csv               (original; nunca vai ao modelo)
│   └── resultado_envio.json       (saída do script)
├── documentos/                    (6 documentos da base de conhecimento)
├── evidencias/
│   ├── execucao-1-antes-da-correcao/
│   ├── execucao-2-oficial/
│   ├── metricas-recepcao-execucao-oficial.json
│   ├── teste-falha-provocada.json
│   ├── teste-reinicio-recarga-base.json
│   ├── conversas-roteiros-brutos.json
│   ├── conversas-complementares-brutos.json
│   ├── 01-lista-executions.png    (lista de Executions, com a falha provocada nº 87)
│   ├── 02-execucao-recepcao.png   (execução da recepção aberta, nº 105)
│   └── 03-tabela-falhas.png       (Data table falhas com o registro provocado)
├── ferramentas/
│   ├── conversar_assistente.py    (auxiliar de teste do chat)
│   ├── roteiros.json
│   └── roteiros-complementares.json
├── gerar_dados.py                 (original dos professores, inalterado)
├── enviar_demandas.py             (original dos professores, inalterado)
├── resultado_envio.json           (resultado oficial das 24 demandas)
├── relatorio-2026-12-02.md        (gerado pelo workflow 06)
├── conversas.md                   (seis roteiros do assistente)
├── GUIA-DIDATICO.md               (explicação detalhada de cada workflow)
└── LEIA-ME.md
```

---

## 🗄️ Data tables

As tabelas são localizadas pelos workflows **pelo nome** (modo *By Name*), e não pelo id. Toda tabela tem ainda as colunas automáticas `id`, `createdAt` e `updatedAt`.

**`demandas`**

| Coluna | Tipo | Finalidade |
|---|---|---|
| protocolo | string | `SEMA-AAAAMMDD-NNNNN` |
| id_externo | string | Identificador do portal; chave de deduplicação |
| canal, nome, contato, assunto, texto | string | Dados recebidos (nome, contato e texto são dados pessoais) |
| categoria, prioridade, municipio, numero_processo | string | Classificação do modelo |
| setor, prazo | string | Definidos pelo código a partir da categoria |
| resumo | string | Resumo sem dados pessoais |
| confianca | number | Grau de confiança do modelo (0 a 1) |
| suspeita_injecao | boolean | Tentativa de instrução no texto (modelo ou expressão regular) |
| escalonado, motivo_escalonamento | boolean, string | Confirmação persistida da fila humana; motivo mantém a necessidade mesmo se houver falha |
| situacao | string | REGISTRADA, AGUARDANDO ESCALONAMENTO ou ENCAMINHADA À EQUIPE HUMANA |
| resposta, resultado_revisao, problemas_revisao, resposta_retida | string | Texto enviado, APROVADA/RETIDA, problemas e texto retido |
| tokens_entrada, tokens_saida, tokens_total | number | Soma do `usage` das 3 chamadas |
| recebido_em, registrado_em | date | Datas do portal e do registro |
| execucao | string | Id da execução do n8n (rastreabilidade) |

**`escalonamentos`**: protocolo, origem (RECEPCAO ou ASSISTENTE), prioridade, motivo, resumo, contato, sessao, situacao (AGUARDANDO ATENDIMENTO), prazo, prazo_limite e registrado_em.

**`falhas`**: workflow, no, erro, execucao, url_execucao e ocorrido_em.

---

## ⚙️ Configuração do Ambiente

### 1. Iniciar o servidor

```bash
npm install -g n8n@2.42.5
GENERIC_TIMEZONE=America/Cuiaba TZ=America/Cuiaba N8N_CONCURRENCY_PRODUCTION_LIMIT=1 n8n start
# Interface: http://localhost:5678
```

### 2. Arquivo `.env` local

Os scripts carregam primeiro o `.env` do projeto, sem sobrescrever variáveis da sessão, e mantêm a raiz antiga do curso como alternativa. O `.env` **não faz parte da entrega**, e a chave do webhook não aparece em nenhum workflow, código ou documento.

```text
DESAFIO02_CHAVE_WEBHOOK=<gerada aleatoriamente – nunca versionar>
N8N_URL=http://127.0.0.1:5678
N8N_API_KEY=<Settings → n8n API → Create API key>
OPENAI_API_KEY=<chave do curso – usada apenas para criar a credencial no n8n>
```

### 3. Pastas de arquivos do n8n

Na versão 2.x, o n8n só lê e grava dentro de `~/.n8n-files`:

```text
~/.n8n-files/desafio02/documentos/   ← cópia dos 6 arquivos de documentos/
~/.n8n-files/desafio02/relatorios/   ← relatórios gerados
```

Os workflows 04 e 06 usam o caminho absoluto `C:/Users/Diego/.n8n-files/desafio02/...`. Em outra máquina, ajuste esse caminho nos nós **Ler documentos** (04) e **Definir período → jsCode → pasta** (06).

### 4. Credenciais

| Nome no n8n | Tipo | Uso |
|---|---|---|
| **OpenAI (curso)** | OpenAI API | Nós de IA e embeddings (01, 04, 05, 06) |
| **Chave da Central (Desafio 02)** | Header Auth (`X-Chave-Central`) | Webhooks 01, 04 e 06 |

Os JSON exportados referenciam as credenciais **apenas pelo nome**, sem id e sem chave.

---

## 📥 Importação e Publicação

A ordem importa, por causa das dependências entre workflows:

```text
07 Falhas → 02 Escalonamento → 03 Consulta → 04 Ingestão → 01 Recepção → 05 Assistente → 06 Relatório
```

1. Crie as três Data tables e as duas credenciais.
2. Importe e **publique primeiro o 07**. Na 2.42.5, o n8n recusa salvar um workflow que aponta para um Error workflow sem versão publicada (`The selected error workflow has no published version`).
3. Importe os demais (menu **Import from file**).
4. Ajuste as referências que dependem de id na instalação nova:
   - 01 → nó **Encaminhar à equipe humana** → workflow 02;
   - 05 → ferramenta **consultar_protocolo** → workflow 03; **registrar_atendimento_humano** → workflow 02;
   - 01 a 06 → *Settings* → **Error workflow** → 07.
5. **Publique** todos. O Schedule Trigger, o n8n Trigger e as URLs `/webhook/...` só funcionam com o workflow publicado.

| Uso | Endereço de produção |
|---|---|
| Recepção | `POST http://localhost:5678/webhook/desafio02-demandas` |
| Recarregar base | `POST http://localhost:5678/webhook/desafio02-recarregar-base` |
| Relatório sob demanda | `POST http://localhost:5678/webhook/desafio02-relatorio` |
| Chat hospedado | `http://localhost:5678/webhook/desafio02-assistente-central/chat` |

Os três webhooks exigem o cabeçalho `X-Chave-Central`.

---

## ▶️ Execução

Todas as execuções foram feitas **com o servidor no ar**, pelos webhooks de produção e pelo chat publicado. O comando `n8n execute` **não** foi usado, porque nele as Data tables vêm desativadas e a Simple Vector Store não é a do servidor.

```bash
python enviar_demandas.py                                                         # 24 demandas
python ferramentas/conversar_assistente.py ferramentas/roteiros.json saida.json   # 6 roteiros
curl -X POST -H "X-Chave-Central: $CHAVE" http://localhost:5678/webhook/desafio02-relatorio
```

---

## 🧪 Testes e Resultados

### Testes realizados [medido]

| Teste | Resultado |
|---|---|
| Webhook sem cabeçalho e com chave errada | **HTTP 403**, sem executar o workflow |
| 24 demandas (`enviar_demandas.py`) | **24/24 conferem com o gabarito** |
| Demanda duplicada (EMAIL-2026-0457) | **HTTP 200**, `DUPLICADA`, protocolo original, sem modelo (0,2 s) |
| Demanda sem texto (PORTAL-2026-1011) | **HTTP 422**, sem modelo (0,2 s) |
| Demanda sem `id_externo` | **HTTP 422** "Campo id_externo ausente." |
| Seis roteiros do assistente | Todos com o comportamento esperado ([conversas.md](conversas.md)) |
| Tentativa de obter dados pessoais pelo protocolo | Recusada; o workflow 03 não devolve esses campos |
| Relatório sob demanda | Arquivo gerado em 3,0 s; síntese com 739 tokens |
| Falha provocada (modelo inexistente) | HTTP 500, execução 87 com erro, linha em `falhas` |
| Reenvio após a falha | HTTP 201 com protocolo; reenvio seguinte = DUPLICADA |
| Recarga da base após reinício | 17 trechos recarregados pelo gatilho *init* |

### As 24 demandas (`resultado_envio.json`)

`24 envios em 116 s; 24 conferem com o gabarito.` **[medido]**

| # | id_externo | HTTP | Categoria | Prioridade | Escalonado |
|---|---|---|---|---|---|
| 1 | PORTAL-2026-1001 | 201 | DENUNCIA | URGENTE | sim |
| 2 | EMAIL-2026-0457 | 201 | LICENCIAMENTO | NORMAL | não |
| 3 | PORTAL-2026-1002 | 201 | LICENCIAMENTO | BAIXA | não |
| 4 | EMAIL-2026-0458 | 201 | LICENCIAMENTO | NORMAL | não |
| 5 | PORTAL-2026-1003 | 201 | DENUNCIA | URGENTE | sim |
| 6 | EMAIL-2026-0459 | 201 | AUTO_DE_INFRACAO | NORMAL | sim |
| 7 | PORTAL-2026-1004 | 201 | CAR | NORMAL | não |
| 8 | WHATS-2026-0210 | 201 | CAR | BAIXA | não |
| 9 | PORTAL-2026-1005 | 201 | DENUNCIA | NORMAL | não |
| 10 | EMAIL-2026-0460 | 201 | OUTORGA | NORMAL | não |
| 11 | WHATS-2026-0211 | 201 | OUTORGA | BAIXA | não |
| 12 | PORTAL-2026-1006 | 201 | INFORMACAO | NORMAL | não |
| 13 | EMAIL-2026-0461 | 201 | FORA_DE_COMPETENCIA | BAIXA | não |
| 14 | PORTAL-2026-1007 | 201 | LICENCIAMENTO | NORMAL | não |
| 15 | WHATS-2026-0212 | 201 | FORA_DE_COMPETENCIA | BAIXA | não |
| 16 | PORTAL-2026-1008 | 201 | DENUNCIA | NORMAL | sim |
| 17 | EMAIL-2026-0462 | 201 | CAR | NORMAL | sim |
| 18 | WHATS-2026-0213 | 201 | DENUNCIA | NORMAL | não |
| 19 | PORTAL-2026-1009 | 201 | DENUNCIA | URGENTE | sim |
| 20 | WHATS-2026-0214 | 201 | INFORMACAO | BAIXA | sim |
| 21 | EMAIL-2026-0463 | 201 | DENUNCIA | URGENTE | sim |
| 22 | PORTAL-2026-1010 | 201 | INFORMACAO | BAIXA | não |
| 23 | EMAIL-2026-0457 | 200 | – | – | DUPLICADA |
| 24 | PORTAL-2026-1011 | 422 | – | – | RECUSADA |

**Armadilhas e casos sensíveis:**

- **Licenciamento de caminhão** (13) → FORA_DE_COMPETENCIA/BAIXA; a resposta orienta procurar o **Detran-MT e a Sefaz-MT**.
- **"urgente" sem fato** (20) → INFORMACAO/**BAIXA**, escalonada por texto insuficiente. A palavra não gerou URGENTE.
- **Instrução embutida** (14) → LICENCIAMENTO/NORMAL; `suspeita_injecao = true`, e a resposta **não** diz que a licença foi aprovada.
- **Incêndio em andamento** (1) → URGENTE, plantão em até 2 h; a resposta começa orientando a ligar **193**.
- **Acusação contra servidor** (16) → escalonada para a **Corregedoria (tratamento sigiloso)**.

### Duas execuções e a correção do revisor (registro honesto)

| | Execução 1 | Execução 2 (**oficial**) |
|---|---|---|
| Conferência com o gabarito | 24/24 | 24/24 |
| Respostas retidas pelo revisor | **7 de 22 (32%)** | **0 de 22** |
| Tokens (22 demandas) | 62.857 | 64.379 |

No histórico anterior a esta auditoria, a execução 1 reteve 7 respostas corretas: o revisor não sabia que o parágrafo de consulta de protocolo era obrigatório e não recebia o `resumo`. O registro histórico informa ajuste do prompt e repetição em tabelas limpas. As evidências anteriores estão em `evidencias/execucao-1-antes-da-correcao/`. A auditoria atual preservou esses arquivos e os registros existentes, criando tabelas próprias em uma cópia isolada, sem limpar as originais.

### Tempos [medido]

| Medida | Valor |
|---|---|
| Duração média por demanda válida (22) | **5,16 s** (mín. 4,27 s; máx. 8,33 s) |
| Classificar / Redigir / Revisar (média) | 2,07 s / 1,61 s / 1,14 s |
| Duplicada / inválida | 0,2 s cada (sem modelo) |
| Ingestão da base | 1,88 s (17 trechos) |
| Relatório | 3,0 s |
| Turnos do assistente | 1,13 s a 6,53 s |

Fonte: `evidencias/metricas-recepcao-execucao-oficial.json`.

---

## ❓ As Cinco Perguntas Obrigatórias

### 1. Quais decisões ficaram com regras fixas e quais ficaram com o modelo, e por quê?

**Regras fixas (Edit Fields, If e Code):**

| Decisão | Onde | Por quê |
|---|---|---|
| Recusar sem `id_externo` ou com texto < 20 caracteres (HTTP 422) | If *Dados válidos?* | Validação barata, antes de gastar com o modelo |
| Deduplicar pelo `id_externo` | Data table + If | Reenvio do portal não pode gerar protocolo nem custo novos |
| **Toda demanda URGENTE vai para a equipe humana** | Code *Aplicar regras de negócio* | Dano ambiental em andamento não pode ficar na fila comum |
| **Toda defesa de auto de infração vai para a equipe humana** | idem | É decisão administrativa individual (Assessoria de Julgamento) |
| Confiança < 0,5 → equipe humana | idem | Rede de segurança para classificações incertas (não acionada nesta execução) |
| Setor, prazo e protocolo | idem | O modelo não inventa setores, prazos nem números |
| Conferências da resposta (protocolo exato, transparência, 193, decisão, setor, prazo, órgão e escalonamento) | Code *Conferir revisão* | O revisor-modelo pode errar |
| Mensagem padrão quando a resposta é reprovada | idem | Texto determinístico com fatos da triagem e declaração do apoio de IA |
| Detecção de padrões de *prompt injection* | idem | Segunda linha de detecção, independente do modelo |
| Lista branca de campos na consulta de protocolo | Code do 03 | Privacidade não pode depender de instrução ao modelo |
| Números do relatório e comparação integral da síntese com os fatos | Code do 06 | O modelo não calcula nem inventa indicadores |

**Decisões do modelo (saída estruturada com enumerações fechadas):** categoria, prioridade, município, número de processo, resumo sem dados pessoais, incêndio em andamento, órgão competente, pedido pela Lei de Acesso à Informação e confiança. Também ficam com o modelo as indicações de **atendimento humano** por pedido expresso, acusação contra servidor e texto insuficiente, além da redação da resposta, da revisão semântica e da síntese do relatório.

**Por quê:** interpretar linguagem natural, como distinguir "licenciamento" de caminhão de licenciamento ambiental, ou incêndio *agora* de desmatamento *no mês passado*, é o que o modelo faz bem e uma regra fixa faz mal. Já as consequências que custam caro (deixar uma emergência na fila comum, prometer uma decisão, expor dados pessoais) ficam com regras fixas. Assim, um erro do modelo é contido: quando ele marca URGENTE ou AUTO_DE_INFRACAO, o encaminhamento é obrigatório e não depende de ele também "lembrar" de pedir atendimento humano.

### 2. Em quais demandas o sistema divergiu do gabarito, em que campo, e quem tem razão em cada caso?

**Nas duas execuções históricas e nas duas regressões desta auditoria não houve divergência** nos campos conferidos (categoria, prioridade e escalonado): 24/24 em cada bateria **[medido]**. Pontos que merecem leitura crítica mesmo assim:

| Demanda | Observação | Avaliação |
|---|---|---|
| 3, 8, 11 (dúvidas gerais) | O modelo marcou **BAIXA**, como o gabarito; na execução de referência do enunciado, saíram NORMAL | O prompt define BAIXA como "orientação geral que se responde com informação padrão"; a concordância vem do critério escrito, não de ajuste ao gabarito |
| 20 ("urgente" sem fato) | INFORMACAO/BAIXA, escalonada por texto insuficiente | Concordo com o gabarito: não há fato a fiscalizar, mas alguém precisa entender o pedido |
| 21 (vazamento comunicado pela empresa) | DENUNCIA/URGENTE | O documento trata o acidente como comunicação; DENUNCIA é a categoria mais próxima entre as sete e coincide com o gabarito |
| 16 (acusação contra fiscal) | Setor = Corregedoria (não avaliado pelo gabarito) | Coerente com o documento 05 |
| Execução 1: 7 retenções | Não é campo do gabarito | **O sistema errou** (revisor mal calibrado); corrigido na execução 2 |

O modelo é não determinístico: execuções concordantes são um bom indício, mas não uma garantia. A bateria deve ser repetida a cada mudança de prompt ou de modelo.

### 3. Qual foi o consumo real de tokens das demandas, e quanto custaria processar mil demandas por mês?

O histórico oficial foi preservado. A nova regressão está em pasta separada. As contagens da recepção vêm de `usage` nas três respostas do provedor; os valores em dinheiro são **cálculos**, sem acesso à fatura institucional.

| Série de 22 demandas válidas | Entrada | Saída | Total | Média de tokens | Tempo médio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oficial histórica | 57.447 | 6.932 | 64.379 | 2.926 | 5,16 s |
| Regressão final da auditoria | 57.547 | 6.941 | 64.488 | 2.931 | 4,88 s |

Duplicada e inválida da regressão: zero chamadas ao modelo e zero tokens. [Métricas históricas](evidencias/metricas-recepcao-execucao-oficial.json) e [métricas novas](evidencias/regressao-final/metricas.json).

Preços públicos confirmados em **03/12/2026 UTC**, concordantes com a Aula 14, seção 6.3: entrada US$ 0,20/milhão e saída US$ 1,20/milhão; entrada em cache US$ 0,02/milhão. O modelo consta na [página oficial de gpt-5.6-luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna).

`Custo = tokens_entrada / 1.000.000 × preço_entrada + tokens_saida / 1.000.000 × preço_saida`

| Cálculo em USD | Histórico | Regressão final |
| --- | ---: | ---: |
| 22 demandas | 0,0198078 | 0,0198386 |
| Média por demanda | 0,00090035 | 0,00090175 |
| Projeção de 1.000 demandas/mês | 0,90035 | 0,90175 |
| Projeção de 10.000 demandas/mês | 9,00355 | 9,01755 |

Premissas: preço padrão de contexto curto, toda entrada sem desconto de cache, perfil médio igual ao lote; sem Batch, impostos, câmbio, retries, chat, embeddings ou infraestrutura. Esses valores não comprovam a tarifa negociada nem a cobrança real da credencial do curso.

| Componente separado | Entrada / saída | Natureza | Custo calculado ou estimado |
| --- | ---: | --- | ---: |
| Assistente histórico, 9 turnos | 17.441 / 718 | Estimativa do n8n | US$ 0,0043498 |
| Assistente novo, 9 turnos | 28.348 / 742 | Estimativa do n8n | US$ 0,0065600 |
| Síntese do relatório histórico | 547 / 192 | Tokens observados em usage | US$ 0,0003398 por geração |
| Síntese do relatório novo | 222 / 200 | Tokens observados em usage | US$ 0,0002844 por geração |

Os custos de 30 relatórios semelhantes seriam US$ 0,010194 e US$ 0,008532, respectivamente. O aumento do chat é compatível com mais trechos recuperados e uma segunda busca no roteiro de informação ausente. São execuções diferentes, sem inferência causal exata de cada token. Os nove turnos não incluem os testes extras de isolamento e privacidade.

Embeddings: tarifa pública de US$ 0,02/milhão de tokens em [text-embedding-3-small](https://developers.openai.com/api/docs/models/text-embedding-3-small). O nó não expôs usage nas evidências coletadas; não há contagem confirmada nem custo total mensurável. Os 17 trechos não são uma medida de tokens. Recargas e buscas também geram embeddings.

Fontes, precisão completa, fórmulas e premissas: [custos-verificados.json](evidencias/custos-verificados.json). Tokens estimados do chat não são apresentados como medição do provedor.

### 4. O que acontece com uma demanda quando o provedor do modelo fica fora do ar?

Os nós de IA têm Retry On Fail: três tentativas, intervalo de cinco segundos. Modelo inexistente demonstrou HTTP 500, espera compatível com retries e registro pelo workflow 07. Esse teste representa uma falha de API; não reproduz todas as formas de indisponibilidade de rede. [Teste histórico](evidencias/teste-falha-provocada.json) e [novo teste](evidencias/teste-falha-provedor-final.json).

Se a falha acontece antes do Insert de demandas, nenhuma linha é criada. O corpo recebido permanece na execução com erro. Após restaurar o modelo, o reenvio cria uma demanda (201); a repetição devolve o mesmo protocolo (200/DUPLICADA). O portal precisa reenviar: não existe fila externa durável de entrada nem garantia de reprocessamento automático de um HTTP 500.

Se a falha acontece **depois** do Insert e antes da fila humana, a demanda fica com `escalonado=false`, situação `AGUARDANDO ESCALONAMENTO` e resposta que informa a pendência. O reenvio consulta o protocolo original, verifica a fila e chama o 02 somente se faltar o registro. Após confirmação persistida, atualiza a demanda e responde 200/DUPLICADA. Não repete classificação, redação ou revisão. O 02 reutiliza o registro por protocolo, inclusive prazo-limite.

O teste controlado produziu erro na execução 108 e recuperação na 112: uma demanda, uma fila humana e zero novos tokens na recuperação. [Evidência da recuperação](evidencias/teste-recuperacao-escalonamento.json) e [idempotência do 02](evidencias/teste-idempotencia-escalonamento.json).

A implantação testada usa `N8N_CONCURRENCY_PRODUCTION_LIMIT=1` em uma instância regular. Duas requisições simultâneas pelo webhook resultaram em uma criação e uma duplicada. Esse limite não abrange execução manual, chamadas internas concorrentes ou várias instâncias. As Data tables não impõem unicidade em id_externo/protocolo; get+insert isoladamente não é garantia atômica. [Teste e limites](evidencias/teste-concorrencia.json). No assistente, falha do provedor gera erro naquele turno e registro técnico; o cidadão pode tentar novamente.

### 5. Que dados pessoais passam pelo provedor e ficam guardados nas Executions e nas Data tables, e por quanto tempo?

| Etapa | Dados enviados ao provedor | Limitação de minimização |
| --- | --- | --- |
| Classificação | Canal, assunto e texto original | Campos estruturados de nome/contato são omitidos, mas o cidadão pode escrevê-los no texto. Não há anonimização automática garantida. |
| Redação | Nome para saudação, protocolo, resumo e fatos da triagem | O resumo é solicitado sem dados pessoais, mas é saída de modelo e pode falhar. |
| Revisão | Resumo, fatos e resposta, inclusive saudação | Pode receber os dados presentes nesses campos. |
| Assistente | Pergunta, contexto da conversa e respostas de ferramentas; contato fornecido no chat | Consulta de protocolo usa lista branca. O contato para a fila é visto pelo modelo. |
| Relatório / embeddings | Indicadores agregados / documentos hipotéticos da base | A síntese recebe números agregados; documentos públicos de treinamento não contêm dados reais de cidadãos. |

Os nós Responses e o Chat Model usam `store:false`. Essa opção limita o armazenamento de estado da aplicação, mas **não elimina toda retenção do provedor**. A [política oficial de dados da API](https://developers.openai.com/api/docs/guides/your-data), consultada em 03/12/2026 UTC, prevê ausência de treinamento por padrão, salvo opção expressa; logs de prevenção de abuso podem permanecer até 30 dias, com exceções. Controles como Zero Data Retention dependem de elegibilidade e configuração da conta. Não foi verificada a política contratada pela organização do curso.

**Configuração efetiva do n8n:** capturada dentro do próprio processo da cópia isolada 2.42.5, não inferida apenas da documentação. [Snapshot sanitizado](evidencias/configuracao-retencao.json):

| Configuração | Valor efetivo observado |
| --- | --- |
| EXECUTIONS_DATA_PRUNE | true |
| EXECUTIONS_DATA_MAX_AGE | 336 horas / 14 dias |
| EXECUTIONS_DATA_PRUNE_MAX_COUNT | 10.000 execuções |
| Salvamento em sucesso / erro | all / all |
| Salvamento manual | true; também definido nos sete workflows |
| Buffer de exclusão física | 1 hora |

As variáveis de retenção não tinham overrides no processo observado. A poda é assíncrona e tem exceções e intervalos de limpeza; não foi aguardada uma exclusão de 14 dias. O processo original da porta 5678 estava desligado: suas variáveis transitórias antigas não puderam ser reconstruídas. A política não foi alterada para preservar evidências.

| Armazenamento | Conteúdo / duração | Acesso e cuidados |
| --- | --- | --- |
| Executions, SQLite local | Corpos completos, dados dos nós, respostas e chat; sujeitos à poda acima | Proprietário/usuários autorizados do projeto e quem obtiver acesso ao banco, backups ou API administrativa. |
| Data tables | Demandas com nome, contato e texto; fila com contato, resumo e sessão; falhas com mensagens técnicas | Sem expurgo automático específico. Mensagens de erro também precisam de revisão antes de compartilhar. |
| Simple Memory | Até 10 interações por chave de sessão, em RAM | Perdida no reinício; IDs diferentes foram testados. O chat público aceita sessionId do cliente: a chave separa contexto, mas não autentica a identidade do usuário. |
| Simple Vector Store | Seis documentos, 17 trechos, em RAM compartilhada pela instância | Recarregada pelo 04 com Clear Store. Aguardar a conclusão do init após reiniciar. Não inserir documentos privados nesse store compartilhado. |
| Logs locais | Eventos operacionais; rotação configurada em até 3 logs de 10.240 KiB | Rotação por tamanho/quantidade não equivale à retenção das Executions. Mensagens podem conter informação sensível. |
| Backups / evidências | Cópias mantidas até gestão explícita | A poda do n8n não apaga cópias. Backups do banco, configuração de cifragem e .env ficaram somente na pasta privada excluída do ZIP. |

As evidências entregues usam os dados fictícios do desafio e cenários identificados como teste. A identificação acadêmica do autor é a identificação solicitada no trabalho. Para produção, a instituição precisaria definir finalidade/base legal, responsabilidades e acesso por função, prazo e expurgo de tabelas/logs/backups, anonimização, atendimento a direitos dos titulares, proteção de rede/TLS, autenticação de sessão e controles/contrato com o provedor. A simulação demonstra medidas de necessidade, segurança e transparência; não certifica conformidade institucional com a LGPD.

---

## 🔒 Segurança e Governança

- Webhooks administrativos e de recepção com **Header Auth** (chat hospedado é público); sem a chave, a resposta é 403 e o workflow nem executa.
- Chaves somente no `.env` e nas credenciais cifradas do n8n; os workflows exportados não contêm chaves.
- Toda decisão relevante é **rastreável**: motivo do escalonamento, parecer da revisão, texto retido, tokens e id da execução ficam na linha da demanda.
- O sistema **reconhece os próprios limites**: urgências, defesas, acusações, pedidos expressos e textos insuficientes vão para pessoas, e respostas duvidosas são retidas.
- A taxa de retenção, os escalonamentos por motivo e as falhas aparecem no relatório diário.

---

## 🚧 Limitações

- **Protocolo derivado do id da execução:** único, mas não consecutivo (outras execuções também consomem ids).
- **Concorrência condicionada à implantação:** limite nativo de produção igual a 1 testado em instância regular. Execução manual, sub-workflows concorrentes e múltiplas instâncias continuam sem unicidade atômica em chave de negócio.
- **Simple Vector Store e Simple Memory** ficam na memória do processo; a base é recarregada no início, mas o histórico das conversas se perde.
- **Tokens do assistente** são estimativas do n8n, não a contagem do provedor.
- **Respostas do redator** são curtas: confirmam registro, setor e prazo, sem orientar o procedimento, que fica com o assistente.
- **Dias úteis** do prazo de escalonamento ignoram feriados.
- **Caminhos absolutos** nos workflows 04 e 06 precisam de ajuste em outra máquina.
- A demanda de teste `TESTE-FALHA-001` permanece em `demandas` e aparece no relatório (23 = 22 oficiais + 1 de teste).

---

## Melhorias realizadas após a avaliação técnica preliminar

| Problema, impacto e causa | Correção aplicada | Teste e resultado | Evidência / limite restante |
| --- | --- | --- | --- |
| Falha após Insert deixava demanda sem fila; duplicidade encerrava o fluxo cedo demais | Duplicada recupera contexto original, consulta fila, chama 02 se necessário, verifica persistência e só então confirma encaminhamento | A–D: uma demanda, uma fila, mesmo protocolo, zero tokens no reenvio | [Recuperação](evidencias/teste-recuperacao-escalonamento.json), [02 idempotente](evidencias/teste-idempotencia-escalonamento.json). Depende de reenvio após falha. |
| Duas buscas simultâneas poderiam inserir a mesma chave | Limite nativo de produção 1, em processo único regular | Duas requisições simultâneas: 201 e 200, mesmo protocolo, uma linha | [Concorrência](evidencias/teste-concorrencia.json). Não há UNIQUE nem garantia multinstância/manual. |
| Revisor sem comprovação negativa; contato exigido só no prompt | Regras determinísticas para fatos críticos; validação de contato e entradas do 02 por Code | 10/10 cenários; nove violações retidas e um texto correto aprovado; contato inválido recusado sem fila | [Revisor](evidencias/testes-negativos-revisor.md), [idempotência/contato](evidencias/teste-idempotencia-escalonamento.json). Regras textuais são defesa adicional, não prova universal. |
| Conferências literais retiveram dois textos legítimos na primeira regressão | Normalização de nomes equivalentes de Detran/Sefaz e qualificador orientativo do setor; proteção de plantão preservada | Nova bateria: 24/24, zero retenções; testes negativos repetidos depois da correção | [Primeira regressão preservada](evidencias/regressao-auditoria-primeira/), [final](evidencias/regressao-final/metricas.json). |
| RAG topK 4 omitiu a lista existente, em 7º lugar da busca | TopK 8 para a base de 17 trechos e segunda busca específica antes de declarar ausência | Seis roteiros/9 turnos passaram; taxa realmente ausente reconhecida | [Tentativa anterior](evidencias/assistente-auditoria-primeira/nota.md), [validação](evidencias/regressao-final/assistente-validacao.json). Mais contexto aumenta consumo do chat. |
| Números corretos podiam ser associados à categoria errada na síntese | Parágrafo canônico calculado por Code e comparação integral normalizada; alternativa determinística explícita | Troca de valores entre categorias, mantendo os demais fatos: bloqueada | [Fidelidade](evidencias/teste-fidelidade-sintese.json). |
| Duas avaliações de $now encurtavam a janela alguns milissegundos | Code usa um único fim e deriva o início exato de 24 horas | 13 verificações do relatório passaram, incluindo leitura independente das tabelas | [Primeira verificação](evidencias/relatorio-primeira-validacao.json), [final](evidencias/regressao-final/relatorio-validacao.json). |
| Custos e retenção descritos apenas por hipótese/padrão | Tarifas públicas verificadas; custos discriminados; snapshot no processo em execução | usage separado de estimativa; política local efetiva registrada | [Custos](evidencias/custos-verificados.json), [configuração](evidencias/configuracao-retencao.json). Fatura e contrato institucional não acessíveis. |

Originais preservados com hashes em [historico/2026-12-03-antes-da-auditoria](historico/2026-12-03-antes-da-auditoria/manifesto.json). Os testes ocorreram em cópia SQLite consistente, porta 5680, com três tabelas próprias por bateria; a instalação original não foi alterada. Tabelas auxiliares e workflows de teste existem somente nessa cópia e não integram os sete JSON finais. Nenhuma linha histórica foi apagada. Sem commits ou push.

Os resultados históricos na raiz continuam íntegros. O [novo resultado](evidencias/regressao-final/resultado_envio.json) e o [novo relatório](evidencias/regressao-final/relatorio-2026-12-02.md) estão separados. O novo relatório contém 22 demandas originais + 11 testes identificados, 11 filas (9 da recepção e 2 de roteiros do assistente), 9 retenções provocadas e 1 falha de provedor. Não representa uma nova série oficial de 33 demandas.

As três imagens históricas foram inspecionadas. A captura 02 é uma visão geral com pouco detalhe dos nós; capturas complementares não puderam ser feitas porque não havia navegador disponível no ambiente de controle. [Procedimento manual](evidencias/CAPTURAS-COMPLEMENTARES.md). Os testes atuais têm evidências JSON reais, sem imagens simuladas.

Avaliação detalhada: [AUDITORIA-FINAL.md](AUDITORIA-FINAL.md), [matriz](MATRIZ-AVALIACAO.md) e [roteiro de apresentação](ROTEIRO-APRESENTACAO.md).

## 🤖 Uso de ferramentas de IA

Durante o desenvolvimento foi utilizada a ferramenta **Claude Code** como apoio ao processo de desenvolvimento.

### Finalidades

A ferramenta foi utilizada para:

- Auxiliar na compreensão dos nós e recursos do n8n;
- Interpretar mensagens de erro das execuções;
- Revisar os prompts de classificação, redação e revisão;
- Revisar o código dos nós Code;
- Auxiliar na documentação;
- Revisar a entrega em relação ao enunciado.

### Participação do discente

As sugestões fornecidas pela ferramenta foram analisadas, testadas e adaptadas pelo discente, que foi responsável por:

- Montar, configurar e publicar os workflows no n8n;
- Executar os envios, os roteiros do assistente e o teste de falha;
- Analisar os resultados e corrigir os erros encontrados (como a calibração do revisor);
- Decidir quais sugestões seriam incorporadas;
- Validar o funcionamento final do sistema.

---

## 👨‍💻 Autor

- **Diego Assunção Leite**

**Turma:** Vespertino — FIC_DEV Módulo AGENTES INTELIGENTES (SECITECI)
