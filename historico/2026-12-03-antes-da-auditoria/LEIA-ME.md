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
    V["Webhook (Header Auth) → Edit Fields → If<br/>HTTP 422 se inválida"] --> D["Data table: busca id_externo<br/>HTTP 200 DUPLICADA se existir"]
    D --> C1["IA 1 · Classificar<br/>JSON Schema estrito"] --> R["Code · regras fixas,<br/>protocolo, setor, prazo"]
    R --> C2["IA 2 · Redigir"] --> C3["IA 3 · Revisar<br/>{aprovada, problemas}"] --> K["Code · conferência fixa<br/>+ resposta padrão se retida"]
    K --> G["Data table: grava demanda"] --> E{"Escalonar?"}
  end
  E -- sim --> W2["02 Escalonamento humano<br/>(sub-workflow)"]
  E --> H["Respond to Webhook<br/>HTTP 201 + contrato JSON"]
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
- **Implementação**: o workflow 06 dispara às 18h (`timezone = America/Cuiaba` nas configurações), por execução manual ou por webhook sob demanda. Lê as três Data tables, e o Code *Calcular indicadores* produz demandas por categoria, prioridade e situação, casos encaminhados com motivo, respostas retidas, falhas do período e tokens (total e média). O modelo redige **apenas** um parágrafo de síntese; se ela citar um número que não está nos indicadores, é descartada. *Convert to File* e *Read/Write Files from Disk* gravam o arquivo em `~/.n8n-files/desafio02/relatorios/`. Exemplo gerado: **[relatorio-2026-12-02.md](relatorio-2026-12-02.md)**.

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
| escalonado, motivo_escalonamento | boolean, string | Decisão de escalonamento e sua origem |
| situacao | string | REGISTRADA ou ENCAMINHADA À EQUIPE HUMANA |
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
GENERIC_TIMEZONE=America/Cuiaba TZ=America/Cuiaba n8n start
# Interface: http://localhost:5678
```

### 2. Arquivo `.env` (raiz do curso)

Os scripts originais carregam o `.env` da raiz do curso (`BASE.parents[2]`). O `.env` **não faz parte da entrega**, e a chave do webhook não aparece em nenhum workflow, código ou documento.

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

Os workflows 04 e 06 usam o caminho absoluto `C:/Users/Diego/.n8n-files/desafio02/...`. Em outra máquina, ajuste esse caminho nos nós **Ler documentos** (04) e **Definir período → pasta** (06).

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

Na execução 1, o revisor reteve 7 respostas, e **o redator estava correto**: o revisor não sabia que o parágrafo final sobre a consulta pelo protocolo era obrigatório e não recebia o `resumo` dos fatos. Corrigi o prompt do revisor, sem mexer nas conferências determinísticas, limpei as tabelas e repeti o envio. As evidências da execução 1 estão em `evidencias/execucao-1-antes-da-correcao/`. Nas 7 retenções, o sistema funcionou como projetado: enviou a mensagem padrão segura e guardou o texto gerado para revisão humana.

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
| Conferências da resposta (protocolo, declaração de IA, 193, ausência de frases de decisão) | Code *Conferir revisão* | O revisor-modelo pode errar |
| Mensagem padrão quando a resposta é reprovada | idem | Alternativa segura, sem texto gerado |
| Detecção de padrões de *prompt injection* | idem | Segunda linha de detecção, independente do modelo |
| Lista branca de campos na consulta de protocolo | Code do 03 | Privacidade não pode depender de instrução ao modelo |
| Números do relatório e descarte de síntese com número inexistente | Code do 06 | O modelo não calcula nem inventa indicadores |

**Decisões do modelo (saída estruturada com enumerações fechadas):** categoria, prioridade, município, número de processo, resumo sem dados pessoais, incêndio em andamento, órgão competente, pedido pela Lei de Acesso à Informação e confiança. Também ficam com o modelo as indicações de **atendimento humano** por pedido expresso, acusação contra servidor e texto insuficiente, além da redação da resposta, da revisão semântica e da síntese do relatório.

**Por quê:** interpretar linguagem natural, como distinguir "licenciamento" de caminhão de licenciamento ambiental, ou incêndio *agora* de desmatamento *no mês passado*, é o que o modelo faz bem e uma regra fixa faz mal. Já as consequências que custam caro (deixar uma emergência na fila comum, prometer uma decisão, expor dados pessoais) ficam com regras fixas. Assim, um erro do modelo é contido: quando ele marca URGENTE ou AUTO_DE_INFRACAO, o encaminhamento é obrigatório e não depende de ele também "lembrar" de pedir atendimento humano.

### 2. Em quais demandas o sistema divergiu do gabarito, em que campo, e quem tem razão em cada caso?

**Nas duas execuções completas não houve divergência** nos campos conferidos (categoria, prioridade e escalonado): 24/24 nas duas **[medido]**. Pontos que merecem leitura crítica mesmo assim:

| Demanda | Observação | Avaliação |
|---|---|---|
| 3, 8, 11 (dúvidas gerais) | O modelo marcou **BAIXA**, como o gabarito; na execução de referência do enunciado, saíram NORMAL | O prompt define BAIXA como "orientação geral que se responde com informação padrão"; a concordância vem do critério escrito, não de ajuste ao gabarito |
| 20 ("urgente" sem fato) | INFORMACAO/BAIXA, escalonada por texto insuficiente | Concordo com o gabarito: não há fato a fiscalizar, mas alguém precisa entender o pedido |
| 21 (vazamento comunicado pela empresa) | DENUNCIA/URGENTE | O documento trata o acidente como comunicação; DENUNCIA é a categoria mais próxima entre as sete e coincide com o gabarito |
| 16 (acusação contra fiscal) | Setor = Corregedoria (não avaliado pelo gabarito) | Coerente com o documento 05 |
| Execução 1: 7 retenções | Não é campo do gabarito | **O sistema errou** (revisor mal calibrado); corrigido na execução 2 |

O modelo é não determinístico: duas execuções concordantes são um bom indício, mas não uma garantia. A bateria deve ser repetida a cada mudança de prompt ou de modelo.

### 3. Qual foi o consumo real de tokens das demandas, e quanto custaria processar mil demandas por mês?

**Consumo medido** (campo `usage` das 3 chamadas, gravado na Data table), nas 22 demandas válidas da execução oficial:

| Chamada | Entrada (média) | Saída (média) | Entrada (total) | Saída (total) |
|---|---:|---:|---:|---:|
| Classificar | 1.440 | 164 | 31.678 | 3.610 |
| Redigir | 530 | 113 | 11.665 | 2.483 |
| Revisar | 641 | 38 | 14.104 | 839 |
| **Total** | **2.611** | **315** | **57.447** | **6.932** |

**Total: 64.379 tokens, média de 2.926 por demanda [medido].** Duplicadas e inválidas consomem 0 tokens. A referência do enunciado cita cerca de 2 mil por demanda; a diferença vem do prompt de classificação mais detalhado (cerca de 1.400 tokens de instrução fixa).

**Custo [estimado]**, com o preço do `gpt-5.6-luna` citado na Aula 14 (US$ 0,20 por milhão de tokens de entrada e US$ 1,20 por milhão de saída) **[não verificado no site do provedor nesta data]**:

| Item | Tokens | Custo |
|---|---:|---:|
| 22 demandas | 64.379 [medido] | US$ 0,0198 |
| Por demanda | 2.926 [medido] | US$ 0,0009 |
| **1.000 demandas/mês** | ≈ 2,9 milhões | **≈ US$ 0,90/mês** |
| Relatório diário | 739/dia [medido] | ≈ US$ 0,01/mês |
| Assistente (9 turnos) | ≈ 18.159 (estimativa do n8n) | ≈ US$ 0,004 |

Nesse volume, o custo do modelo não decide a adoção. O que decide é a qualidade dos critérios, o tempo de revisão humana e o tratamento dos dados.

### 4. O que acontece com uma demanda quando o provedor do modelo fica fora do ar?

Comportamento **demonstrado** no teste de falha provocada (nome de modelo inexistente no nó de classificação):

1. **Retry On Fail:** cada nó de IA tenta 3 vezes, com 5 s entre as tentativas. No teste, o portal só recebeu a resposta depois de **16,7 s [medido]**.
2. Esgotadas as tentativas, a execução termina em erro (execução 87), e o portal recebe **HTTP 500**.
3. O workflow 07 grava em `falhas` o workflow, o nó ("Classificar demanda"), a mensagem, o id e o link da execução e o horário.
4. **A demanda não é perdida nem fica registrada pela metade.** A gravação em `demandas` só acontece depois das três chamadas ao modelo, então nada foi registrado e nenhum protocolo foi emitido. O texto completo fica guardado na execução com erro.
5. **O reenvio é seguro:** com o modelo restaurado, o mesmo `id_externo` recebeu HTTP 201 com protocolo; um segundo reenvio devolveu DUPLICADA, e há uma única linha na tabela **[medido]** (`evidencias/teste-falha-provocada.json`).

O portal deve tratar o HTTP 500 como "tente de novo mais tarde"; a deduplicação garante que repetir não gera duplicatas.

**Limite conhecido:** se a falha ocorrer **depois** da gravação em `demandas` (por exemplo, no sub-workflow de escalonamento), a demanda fica registrada e o portal recebe 500. Um reenvio receberia DUPLICADA, e o escalonamento poderia ficar faltando. Esse caso aparece na tabela `falhas` e no relatório diário para correção manual.

No **assistente**, a indisponibilidade do provedor faz o chat devolver erro para aquela mensagem; a falha é registrada, e o cidadão pode repetir a pergunta.

### 5. Que dados pessoais passam pelo provedor e ficam guardados nas Executions e nas Data tables, e por quanto tempo?

**Passam pelo provedor (OpenAI):**

| Chamada | Dados enviados | Minimização |
|---|---|---|
| Classificar | canal, assunto e **texto** do cidadão (pode conter nomes, locais e relatos) | Nome, e-mail e telefone **não** são enviados |
| Redigir | **nome** (saudação), protocolo, categoria, resumo sem dados pessoais, setor e prazo | O texto original não é reenviado |
| Revisar | resumo, fatos e a resposta (que contém o nome) | – |
| Assistente | tudo o que o cidadão digita, inclusive o **contato** informado para o escalonamento | A consulta de protocolo usa lista branca |
| Relatório e embeddings | só indicadores agregados e documentos institucionais | Nenhum dado pessoal |

Os nós do modelo usam `store: false`, pedindo ao provedor que não guarde as respostas. A retenção do lado do provedor segue a política dele **[não verificado]**.

**Nas Executions** (banco SQLite em `~/.n8n/`): os dados **completos** de cada nó, ou seja, o corpo recebido (nome, e-mail, telefone, texto), as entradas e saídas do modelo e as mensagens do chat. Pelo padrão da instalação, as execuções são apagadas após **336 horas (14 dias)** ou acima de 10 mil execuções **[padrão documentado; a poda não foi observada neste trabalho]**.

**Nas Data tables, por tempo indeterminado** (não há expurgo automático): `demandas` guarda nome, contato, texto e resposta; `escalonamentos` guarda contato e sessão; `falhas` guarda só metadados técnicos.

**Na memória do processo:** o Simple Memory guarda as últimas 10 mensagens de cada sessão até o reinício.

**Recomendação:** definir prazo de retenção e anonimização para `demandas` e `escalonamentos`, restringir o acesso à pasta `.n8n` e às cópias de segurança e registrar a base legal do tratamento (LGPD).

---

## 🔒 Segurança e Governança

- Webhooks de entrada com **Header Auth**; sem a chave, a resposta é 403 e o workflow nem executa.
- Chaves somente no `.env` e nas credenciais cifradas do n8n; os workflows exportados não contêm chaves.
- Toda decisão relevante é **rastreável**: motivo do escalonamento, parecer da revisão, texto retido, tokens e id da execução ficam na linha da demanda.
- O sistema **reconhece os próprios limites**: urgências, defesas, acusações, pedidos expressos e textos insuficientes vão para pessoas, e respostas duvidosas são retidas.
- A taxa de retenção, os escalonamentos por motivo e as falhas aparecem no relatório diário.

---

## 🚧 Limitações

- **Protocolo derivado do id da execução:** único, mas não consecutivo (outras execuções também consomem ids).
- **Deduplicação sem trava:** dois envios simultâneos do mesmo `id_externo` poderiam passar pela busca antes da gravação.
- **Simple Vector Store e Simple Memory** ficam na memória do processo; a base é recarregada no início, mas o histórico das conversas se perde.
- **Tokens do assistente** são estimativas do n8n, não a contagem do provedor.
- **Respostas do redator** são curtas: confirmam registro, setor e prazo, sem orientar o procedimento, que fica com o assistente.
- **Dias úteis** do prazo de escalonamento ignoram feriados.
- **Caminhos absolutos** nos workflows 04 e 06 precisam de ajuste em outra máquina.
- A demanda de teste `TESTE-FALHA-001` permanece em `demandas` e aparece no relatório (23 = 22 oficiais + 1 de teste).

---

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
