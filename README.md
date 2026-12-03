# Central de Demandas Ambientais com n8n

Sistema acadêmico que recebe demandas, classifica com IA, registra protocolo, revisa a resposta e encaminha casos sensíveis à equipe humana. Inclui assistente com memória/RAG, consulta sem dados pessoais, relatório diário e tratamento de falhas.

**Autor:** Diego Assunção Leite. **Curso:** FIC_DEV — Agentes Inteligentes, SECITECI / Escola Técnica Estadual de Cuiabá. **Professores:** Prof. Dr. Benevid Felix da Silva e Prof. Dr. Robson Gomes de Melo.

Os dados e os procedimentos do exercício são fictícios. O projeto não representa procedimentos oficiais da SEMA-MT.

## Leitura para correção

1. [LEIA-ME.md](LEIA-ME.md): importação, execução, esquema das três tabelas e respostas às cinco perguntas obrigatórias.
2. [resultado_envio.json](resultado_envio.json): **bateria final corrigida**, com 24 respostas e conferência com o gabarito. A cópia em [dados/resultado_envio.json](dados/resultado_envio.json) é idêntica.
3. [conversas.md](conversas.md): seis roteiros finais, nove turnos, ferramentas, tempos e tokens por turno.
4. [relatorio-2026-12-02.md](relatorio-2026-12-02.md): relatório real gerado pelo 06 após os testes.
5. [MATRIZ-AVALIACAO.md](MATRIZ-AVALIACAO.md) e [AUDITORIA-FINAL.md](AUDITORIA-FINAL.md): requisitos oficiais, evidências e avaliação técnica justificada.
6. [evidencias/](evidencias/): capturas, uso de tokens, transcrições e testes de falha, recuperação e revisor. [Proveniência](evidencias/proveniencia-final.json) identifica as execuções e cópias promovidas.

## Resultado oficial desta entrega

| Indicador | Resultado |
| --- | ---: |
| Envios conferidos com o gabarito | **24/24** |
| Válidas / duplicada / inválida | **22 / 1 / 1** |
| Urgências / encaminhamentos no acervo | **4 / 8** |
| Respostas retidas no acervo | **0** |
| Tokens das 22 válidas, usage do provedor | **64.488** = 57.547 entrada + 6.941 saída |
| Média por válida | **2.931 tokens** |
| Tempo médio no servidor / via HTTP | **4,88 s / 4,95 s** |
| Revisor em testes controlados | **10/10 cenários**: nove violações retidas e um texto correto aprovado |
| Assistente final | **6 roteiros / 9 turnos**; 29.090 tokens estimados pelo n8n |

As métricas principais são da regressão final, execuções 177–208, de 02/12/2026 à noite no fuso America/Cuiaba. Não são os 64.379 tokens da execução anterior. Os resultados antigos permanecem no histórico local, fora do pacote limpo.

O relatório contém **33 demandas**, porque sua janela inclui as 22 originais e **11 testes complementares explicitamente identificados**. As 9 retenções do relatório foram provocadas nos testes do revisor; não são retenções do acervo oficial. As 11 filas incluem 9 de recepção e 2 de sessões de teste do assistente. A falha do modelo é a execução 220; a síntese do relatório teve 422 tokens separados do consumo das demandas.

## Sete workflows obrigatórios

| Arquivo | Responsabilidade |
| --- | --- |
| [01](workflows/01-recepcao-demandas.json) | Recepção, validação, deduplicação, três chamadas IA, confirmação de fila e contrato HTTP |
| [02](workflows/02-escalonamento-humano.json) | Fila humana compartilhada, validação de contato e reutilização por protocolo |
| [03](workflows/03-consulta-protocolo.json) | Consulta nas tabelas de demandas/fila por lista branca |
| [04](workflows/04-ingestao-base-conhecimento.json) | Seis documentos, embeddings, 17 trechos e recarga no reinício |
| [05](workflows/05-assistente-central.json) | Chat com Simple Memory, RAG e duas ferramentas de sub-workflow |
| [06](workflows/06-relatorio-diario.json) | Relatório às 18h/Cuiabá, indicadores pelo Code e síntese conferida |
| [07](workflows/07-tratamento-falhas.json) | Error Trigger e registro técnico de falhas |

```mermaid
flowchart LR
  Portal --> A[01 Recepção]
  A --> D[(demandas)]
  A --> F[02 Fila humana]
  F --> E[(escalonamentos)]
  B[05 Assistente] --> F
  B --> C[03 Consulta]
  C --> D
  C --> E
  K[04 Ingestão] --> V[(Base vetorial em RAM)]
  B --> V
  D --> R[06 Relatório]
  E --> R
  X[07 Falhas] --> T[(falhas)]
  T --> R
```

Os seis primeiros apontam para o 07 como Error workflow. Os sete exports finais usam credenciais somente por nome e as três tabelas de negócio por nome. A lógica de atendimento está no n8n; os scripts apenas reproduzem testes e coletam evidências.

## Como executar

Use **n8n 2.42.5**, Node.js compatível, OpenAI **gpt-5.6-luna**, embeddings **text-embedding-3-small** e **America/Cuiaba**. Crie as tabelas pelo [esquema exato](dados/esquema-data-tables.json), as credenciais OpenAI (curso) e Header Auth X-Chave-Central, ajuste os caminhos de arquivos e importe/publice **07 → 02 → 03 → 04 → 01 → 05 → 06**. Se os IDs forem recriados, selecione novamente os destinos dos sub-workflows e o Error workflow. O [LEIA-ME](LEIA-ME.md) detalha cada campo e caminho.

Mantenha `N8N_CONCURRENCY_PRODUCTION_LIMIT=1` na instância regular única usada para esse cenário. Depois de carregar a base e definir as variáveis locais conforme .env.example:

```powershell
python -m pip install httpx python-dotenv
python enviar_demandas.py --saida evidencias/minha-execucao/resultado_envio.json
python ferramentas/conversar_assistente.py ferramentas/roteiros.json evidencias/minha-execucao/conversas.json
```

Use tabelas de teste vazias para reproduzir 22 criações. Ajuste os protocolos e sessões dos roteiros para sua própria execução. Não apague os dados existentes. O chat e os webhooks precisam estar publicados e no mesmo processo do n8n; não use n8n execute.

## Evidências visuais e pacote

As três capturas obrigatórias são [lista de Executions](evidencias/01-lista-executions.png), [execução de recepção aberta](evidencias/02-execucao-recepcao.png) e [tabela de falhas](evidencias/03-tabela-falhas.png). As três são capturas reais da versão final (execuções 220/222, 177 e falha 220), aprovadas por inspeção vinculada ao SHA256 em [validacao-capturas.json](evidencias/validacao-capturas.json); o [procedimento de captura](evidencias/CAPTURAS-COMPLEMENTARES.md) informa os IDs e as telas.

O arquivo **Desafio-02-Central-de-Demandas-Ambientais-Entrega-Final.zip** contém os arquivos listados em [arquivos-entrega.json](ferramentas/arquivos-entrega.json) e as pastas workflows/ e documentos/. Excluem histórico, roteiro oral, ambientes privados, arquivos temporários, .env real, chaves e banco n8n. Os documentos consultados do curso não são redistribuídos; os seis documentos hipotéticos e os scripts originais necessários ao exercício são mantidos. [Validação do conteúdo](evidencias/validacao-entrega.json).

## Limites e governança

A recuperação da fila depende de reenvio após HTTP 500. O limite de produção 1 não garante unicidade de chamadas internas/manuais paralelas ou de várias instâncias. Protocolo deriva da execução e não é consecutivo. Memória/base ficam em RAM; a memória se perde no reinício e a base precisa terminar a recarga. SessionId público não autentica titularidade. A consulta só expõe campos permitidos, mas metadados são acessíveis por protocolo. Dias úteis não incluem calendário de feriados.

Custos são cálculos, sem fatura institucional; tokens do chat são estimativas; embeddings não tiveram usage exposto. A retenção efetiva observada foi poda ativa, 336 horas/10 mil execuções, com salvamento de sucesso/erro/manual; tabelas, logs e backups têm ciclos próprios. store:false não elimina toda retenção do provedor. As cinco respostas do LEIA-ME apresentam fontes, medições e limitações.
