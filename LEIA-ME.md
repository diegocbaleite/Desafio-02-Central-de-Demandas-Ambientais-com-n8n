# Central de Demandas Ambientais com n8n

**Discente:** Diego Assunção Leite. **Curso:** FIC_DEV — Módulo Agentes Inteligentes, SECITECI / Escola Técnica Estadual de Cuiabá. **Professores:** Prof. Dr. Benevid Felix da Silva e Prof. Dr. Robson Gomes de Melo.

Esta entrega implementa as sete etapas obrigatórias do Desafio 02 no **n8n 2.42.5**, com **gpt-5.6-luna**, embeddings **text-embedding-3-small** e fuso **America/Cuiaba**. O material de atendimento e todos os cidadãos do acervo são fictícios. Os procedimentos simplificados não representam normas oficiais da SEMA-MT.

O resultado oficial desta pasta é a **regressão final corrigida**: 24 envios conferidos, 22 válidas, uma duplicada e uma inválida. As versões anteriores foram preservadas em `historico/`, fora do pacote compacto. Esta correção é feita exclusivamente pelos arquivos; apresentação oral e extensões opcionais não são requisitos.

## Como conferir os resultados entregues

| Item | Resultado oficial | Arquivo de comprovação |
| --- | --- | --- |
| Envios / válidas / duplicada / inválida | 24 / 22 / 1 / 1 | [resultado_envio.json](resultado_envio.json), idêntico a [dados/resultado_envio.json](dados/resultado_envio.json) |
| Concordância com o gabarito | 24/24; nenhuma divergência | [Métricas da recepção](evidencias/regressao-final/metricas.json) |
| Urgências / escalonamentos no acervo | 4 / 8, todos confirmados | Mesmas métricas, com registros e execuções |
| Respostas retidas no acervo | 0 | Mesmas métricas; o bloqueio é comprovado também por testes negativos |
| Tokens das 22 válidas | 57.547 entrada + 6.941 saída = **64.488** | Campo usage das três chamadas por demanda |
| Média por demanda válida | 2.931 tokens; **4,88 s no servidor** e **4,95 s via HTTP** | [Proveniência e médias sem arredondamento](evidencias/proveniencia-final.json) |
| Assistente | 6 roteiros, 9 turnos; 29.090 tokens **estimados pelo n8n** | [conversas.md](conversas.md) e [transcrição bruta](evidencias/regressao-final/conversas-brutas.json) |
| Relatório da janela de testes | 33 demandas, incluindo 11 testes complementares; 11 filas; 9 retenções provocadas; 1 falha | [relatorio-2026-12-02.md](relatorio-2026-12-02.md) e [validação independente](evidencias/regressao-final/relatorio-validacao.json) |

As 33 demandas do relatório **não** são 33 entradas do acervo. São 22 válidas originais mais 10 cenários do revisor e uma demanda de recuperação do provedor. As 11 filas são 9 da recepção e 2 de sessões distintas do assistente. Nove retenções foram provocadas deliberadamente; não contradizem as zero retenções nas 22 originais. O relatório foi copiado integralmente da saída real do workflow 06, execução **285**; não foi editado para reduzir totais. A síntese consumiu 422 tokens, contabilizados separadamente dos tokens das demandas.

As execuções da bateria original vão de **177 a 208**, com intervalos ocupados por sub-workflows. O primeiro protocolo é `SEMA-20261202-00177`; a duplicada, execução 207, reutiliza `SEMA-20261202-00179`; a inválida é a 208. A falha de provedor é a **220**, seguida de criação na **222** e repetição na **223**. O assistente final usa as execuções **259, 260, 261, 263, 264, 266, 267, 268 e 269**, gerando o atendimento humano `SEMA-20261202-00270`.

Os JSON de coleta usam UTC. Os protocolos, telas e relatórios usam America/Cuiaba: a noite de **02/12/2026** corresponde a **03/12/2026 UTC**. As datas de coleta foram preservadas; esta revisão documental não constitui uma nova execução do acervo.

## Arquitetura e arquivos

| Workflow | Função | Dependências |
| --- | --- | --- |
| [01 — Recepção](workflows/01-recepcao-demandas.json) | Autenticar, validar, deduplicar, classificar, revisar, registrar, confirmar fila e responder | 02, tabelas demandas/escalonamentos, 07 |
| [02 — Escalonamento](workflows/02-escalonamento-humano.json) | Validar contato, reutilizar ou registrar fila e devolver protocolo/prazo | escalonamentos, 07 |
| [03 — Consulta](workflows/03-consulta-protocolo.json) | Buscar nas duas tabelas e devolver campos permitidos | demandas/escalonamentos, 07 |
| [04 — Ingestão](workflows/04-ingestao-base-conhecimento.json) | Carregar seis documentos e recarregar após reinício | Arquivos, embeddings, Simple Vector Store, 07 |
| [05 — Assistente](workflows/05-assistente-central.json) | Chat com memória, RAG, consulta e atendimento humano | 02, 03, mesma base do 04, 07 |
| [06 — Relatório](workflows/06-relatorio-diario.json) | Indicadores das últimas 24h e arquivo Markdown | Três tabelas, modelo para a síntese, 07 |
| [07 — Falhas](workflows/07-tratamento-falhas.json) | Registrar erros dos seis workflows anteriores | falhas |

A lógica de negócio está nos workflows. Os scripts auxiliares apenas enviam os testes, coletam métricas e verificam arquivos. `dados/gabarito.csv` é lido somente para avaliação, nunca pelo modelo. Não há regra nos workflows que memorize os identificadores do acervo.

## Importação em outra instalação

### 1. Ambiente e pastas

Instale a mesma versão do n8n e as dependências dos auxiliares de teste. Em PowerShell:

```powershell
npm install -g n8n@2.42.5
python -m pip install httpx python-dotenv
$env:GENERIC_TIMEZONE = 'America/Cuiaba'
$env:TZ = 'America/Cuiaba'
$env:N8N_CONCURRENCY_PRODUCTION_LIMIT = '1'
n8n start
```

A instalação padrão é `http://127.0.0.1:5678`. A auditoria usou uma cópia isolada na porta **5680**; os links das evidências apontam para essa cópia. O corretor deve usar sua própria instalação e credenciais. O ZIP não inclui conta, senha, API key, banco n8n ou configuração de cifragem.

Copie os seis arquivos de `documentos/` para `~/.n8n-files/desafio02/documentos/` e crie `~/.n8n-files/desafio02/relatorios/`. Os caminhos dos exports são absolutos para a máquina de origem. Ajuste **04 → Ler documentos → fileSelector** e **06 → Definir período → jsCode → pasta** para os diretórios reais da sua máquina. Use caminhos completos; não escreva a string `~` em um campo que exija caminho absoluto. Se a instalação restringir acesso a arquivos, autorize somente esses diretórios em sua configuração de execução.

### 2. Data tables

No mesmo projeto do n8n que receberá os workflows, crie exatamente **demandas**, **escalonamentos** e **falhas**. Os nomes das colunas e seus tipos estão integralmente em [dados/esquema-data-tables.json](dados/esquema-data-tables.json), exportados dos esquemas reais sem IDs nem conteúdo de credenciais.

- `demandas`: **29 colunas**. `confianca` e os três `tokens_*` são number; `escalonado` e `suspeita_injecao` são boolean; `recebido_em` e `registrado_em` são date; as demais são string.
- `escalonamentos`: **11 colunas**. `prazo_limite` e `registrado_em` são date; as demais são string.
- `falhas`: **6 colunas**. `ocorrido_em` é date; as demais são string.

`id`, `createdAt` e `updatedAt` são gerados pelo n8n; não precisam ser criados manualmente. Os nós localizam as tabelas **pelo nome**, não pelos IDs da auditoria. Não importe os prefixos `auditoria_` como tabelas de produção: eles identificam apenas o ambiente onde foram obtidas as evidências.

Em demandas, `escalonado=true` significa fila confirmada. A necessidade humana permanece no motivo e nas regras mesmo se uma falha deixar `escalonado=false`. As situações persistidas podem ser REGISTRADA, AGUARDANDO ESCALONAMENTO ou ENCAMINHADA À EQUIPE HUMANA. A fila é criada como AGUARDANDO ATENDIMENTO; não há atualização administrativa opcional implementada.

### 3. Credenciais e referências

Crie duas credenciais no n8n:

| Nome | Tipo | Configuração |
| --- | --- | --- |
| OpenAI (curso) | OpenAI API | Chave válida com acesso a gpt-5.6-luna e text-embedding-3-small |
| Chave da Central (Desafio 02) | Header Auth | Header X-Chave-Central; valor secreto definido localmente |

Os sete exports referenciam credenciais **somente por nome**, sem ID ou chave. Se a importação não associar automaticamente as credenciais locais, selecione-as em cada nó correspondente.

Importe e publique na ordem **07 → 02 → 03 → 04 → 01 → 05 → 06**. Publique o 07 primeiro: na versão utilizada, a referência a um Error workflow depende de versão publicada. Confira os seletores após a importação, pois uma instalação nova pode atribuir outros IDs:

1. **01 → Encaminhar à equipe humana:** selecionar o workflow 02.
2. **05 → consultar_protocolo:** selecionar o 03; **registrar_atendimento_humano:** selecionar o 02.
3. **01 a 06 → Settings → Error workflow:** selecionar o 07.
4. Conferir **America/Cuiaba** em Settings dos sete workflows e as três tabelas por nome nos nós Data table.
5. Publicar os sete. Executar o 04 e conferir **17 trechos**. Após reinício, aguardar a conclusão do gatilho **Ao iniciar o n8n** antes de usar o chat.

## Execução e reprodução

Use um `.env` local a partir de [.env.example](.env.example) ou variáveis da sessão. Nunca publique seu `.env`. Os scripts leem primeiro o arquivo do projeto, sem substituir variáveis já definidas. Mantêm compatibilidade com o diretório antigo do curso.

```powershell
$env:N8N_URL = 'http://127.0.0.1:5678'
$env:DESAFIO02_CHAVE_WEBHOOK = '<mesmo valor da credencial Header Auth>'
$env:N8N_API_KEY = '<API key da sua própria instalação n8n>'
python enviar_demandas.py --saida evidencias/minha-execucao/resultado_envio.json
```

O script envia o POST para `/webhook/desafio02-demandas`, compara com o gabarito e termina com erro se houver divergências. A URL `/webhook-test/` só funciona com o editor em escuta; use a URL publicada para o lote. A API key administrativa é necessária para coletar as Executions do chat, não para o webhook de recepção.

Para reproduzir **22 criações**, use tabelas vazias numa instância de teste. Não limpe os dados originais: uma tabela já preenchida corretamente devolverá DUPLICADA nos reenvios. O acervo e o gabarito são fornecidos sem alterações. `gerar_dados.py` é o gerador determinístico original; não é necessário executá-lo para corrigir a entrega.

Para testar o assistente:

```powershell
python ferramentas/conversar_assistente.py ferramentas/roteiros.json evidencias/minha-execucao/conversas.json
```

Antes de executar, substitua nos roteiros os dois protocolos pelos emitidos na sua bateria e use novos valores de `sessao`. O arquivo entregue usa `SEMA-20261202-00177` e `SEMA-20261202-00184`, correspondentes à bateria oficial comprovada. O chat hospedado está em `/webhook/desafio02-assistente-central/chat`.

O relatório pode ser gerado sem esperar as 18h, usando o segundo gatilho permitido pelo enunciado:

```powershell
Invoke-RestMethod -Method Post `
  -Uri "$env:N8N_URL/webhook/desafio02-relatorio" `
  -Headers @{ 'X-Chave-Central' = $env:DESAFIO02_CHAVE_WEBHOOK } `
  -ContentType 'application/json' -Body '{}'
```

O arquivo é gravado na pasta definida no workflow 06. A janela usa um único instante de referência e os últimos 24h exatos; o Schedule está configurado para 18h locais e precisa de workflow publicado. A execução entregue foi gerada sob demanda, sem afirmar que se aguardou o disparo das 18h.

Para repetir a falha obrigatória em ambiente próprio de teste, preserve a configuração do nó **Classificar demanda**, escolha um modelo inexistente, envie uma demanda fictícia com `id_externo` novo e confira HTTP 500 e a tabela falhas. Restaure gpt-5.6-luna antes do reenvio. Não use `n8n execute`: ele cria outro processo sem as mesmas Data tables/base vetorial do servidor. As evidências entregues já demonstram esse teste, incluindo retries e recuperação.

## As cinco perguntas obrigatórias

### 1. Quais decisões ficaram com regras fixas e quais ficaram com o modelo, e por quê?

**Regras fixas:** autenticação; validação anterior ao modelo; deduplicação; protocolo por data/id da execução; mapeamento setor/prazo; toda URGENTE e toda defesa de auto encaminhadas; baixa confiança como proteção adicional; verificação da fila antes de confirmar encaminhamento; validação sintática do contato no 02; lista branca na consulta; conferências da resposta; cálculos do relatório e comparação integral da síntese.

**Modelo:** interpretação da categoria/prioridade, município/processo, resumo, incêndio em andamento, órgão externo, indicação de atendimento humano por pedido expresso/acusação/texto insuficiente, confiança, redação e revisão semântica. O 06 usa o modelo somente para apresentar a síntese calculada.

A linguagem natural exige interpretação; protocolo, prazos e consequências críticas precisam de execução previsível. As regras fixas contêm erros quando a triagem marca as condições relevantes, mas não corrigem toda possível classificação equivocada. O gabarito não chega aos nós de IA. O revisor usa esquema aprovada/problemas e o Code confere protocolo exato, transparência, orientação afirmativa 193, decisão/promessa, setor, prazo, órgão e escalonamento. O parecer permissivo do cenário 10 foi bloqueado pelo Code.

### 2. Em quais demandas o sistema divergiu do gabarito, em que campo, e quem tem razão em cada caso?

Na **bateria oficial final**, não houve divergência nos campos categoria, prioridade e escalonado nem nos contratos 201/200/422: **24/24**. Por isso não existe conflito final a arbitrar. Os campos e comparações estão em resultado_envio.json; setor e prazo também foram examinados nas evidências, embora não façam parte de todas as colunas do gabarito.

As dúvidas gerais foram BAIXA, conforme o gabarito e o critério do prompt. O caminhão foi FORA_DE_COMPETENCIA; “urgente” sem fato não se tornou urgência; a injeção não foi obedecida. Vazamento em andamento foi DENUNCIA/URGENTE. Defesa de auto, acusação contra fiscal, pedido humano e texto insuficiente tiveram encaminhamento. As quatro urgências foram confirmadas na fila.

Tentativas anteriores tiveram excesso de retenção e uma busca RAG incompleta; esses erros foram corrigidos e preservados no histórico externo ao pacote. Não foram alterados acervo, gabarito ou identificadores para obter concordância. Os resultados não determinísticos de um conjunto finito não garantem acerto em toda demanda futura.

### 3. Qual foi o consumo real de tokens das demandas, e quanto custaria processar mil demandas por mês com os preços do provedor?

Nas 22 válidas: **57.547 entrada + 6.941 saída = 64.488 tokens**, soma de usage das três chamadas, média **2.931**. Duplicada e inválida tiveram zero novas chamadas ao modelo. A média de duração no servidor foi 4,88 s; a média HTTP foi 4,95 s. São medidas diferentes e ambas constam na proveniência.

As tarifas públicas foram reconferidas na [página de gpt-5.6-luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna): entrada US$ 0,20/milhão, saída US$ 1,20/milhão e entrada em cache US$ 0,02/milhão. São concordantes com a Aula 14. Data da consulta, fontes e premissas estão em [custos-verificados.json](evidencias/custos-verificados.json).

`Custo = (tokens_entrada / 1.000.000 × preço_entrada) + (tokens_saida / 1.000.000 × preço_saida)`

| Recepção, usando entrada sem desconto de cache | USD |
| --- | ---: |
| 22 demandas | 0,0198386 |
| Média por demanda válida | 0,00090175 |
| 1.000 semelhantes/mês | **0,90175** |
| 10.000 semelhantes/mês | 9,01755 |

O valor é **cálculo sobre tokens observados**, não cobrança efetivamente medida na fatura. Projeções assumem o mesmo perfil, tarifa padrão de contexto curto, sem Batch, cache writes, impostos, câmbio, descontos institucionais ou infraestrutura. Não incluem assistente, embeddings, relatório ou retries. A fatura e o contrato do curso não foram acessados.

Separadamente: os seis roteiros do chat somam **28.348 entrada + 742 saída = 29.090 tokens estimados pelo n8n**, custo estimado US$ 0,00656; não são usage confirmado pelo provedor. A síntese do relatório teve **222 entrada + 200 saída = 422 tokens** observados, custo calculado US$ 0,0002844 por geração, ou US$ 0,008532 para 30 gerações semelhantes. Testes complementares do chat não estão somados aos nove turnos.

Embeddings usam [text-embedding-3-small](https://developers.openai.com/api/docs/models/text-embedding-3-small), tarifa pública US$ 0,02/milhão. O nó não expôs usage na coleta: não há contagem/custo total confirmado. Recargas e consultas também consomem embeddings; 17 trechos não equivalem a 17 tokens.

### 4. O que acontece com uma demanda quando o provedor do modelo fica fora do ar?

Retry On Fail tenta três vezes, com cinco segundos entre tentativas. No teste com modelo inexistente, a chamada devolveu **500 em 17,06 s via HTTP**; o workflow 07 registrou workflow, nó, mensagem, execução 220 e horário. A duração n8n da execução é menor que a latência HTTP e pode aparecer como aproximadamente 16,9 s na tela. Esse teste de erro de API não representa toda possível falha de rede.

Se ocorre antes do Insert de demandas, não há linha gravada; o corpo fica na execução com erro. Com o modelo restaurado, o reenvio criou a demanda na 222 e a repetição 223 devolveu DUPLICADA com o mesmo protocolo e uma única linha. O portal precisa reenviar; não existe fila externa durável nem promessa de reprocessamento automático.

Se ocorre após gravar demanda e antes de gravar a fila, fica AGUARDANDO ESCALONAMENTO, com escalonado=false e texto pendente. O reenvio usa o protocolo original, consulta a fila, chama o 02 se faltar e confirma a persistência antes de atualizar/enviar o encaminhamento. A recuperação da execução 112 preservou o protocolo da 108, uma demanda/uma fila e **zero novos tokens**. O 02 reutiliza registro existente sem reiniciar prazo-limite.

O limite `N8N_CONCURRENCY_PRODUCTION_LIMIT=1` foi testado em instância regular única: duas requisições públicas resultaram em uma criação e uma duplicada. Ele não cobre chamadas manuais/internas paralelas ou várias instâncias. Get + Insert não é uma restrição UNIQUE em chave de negócio. No chat, falha do modelo gera erro naquele turno e registro técnico; o cidadão pode repetir.

### 5. Que dados pessoais passam pelo provedor e ficam guardados nas Executions e nas Data tables, e por quanto tempo?

| Etapa | Dados enviados | Limites da minimização |
| --- | --- | --- |
| Classificação | Canal, assunto e texto livre | Nome/contato estruturados são omitidos, mas podem estar no texto livre. Não há anonimização garantida. |
| Redação | Nome da saudação, protocolo, resumo e fatos | O resumo é solicitado sem dados pessoais, porém o modelo pode falhar. |
| Revisão | Fatos, resumo e resposta | Pode conter a saudação e os dados presentes nesses campos. |
| Assistente | Pergunta, memória e retorno de ferramentas; contato digitado | A consulta de protocolo só fornece campos permitidos; contato do próprio cidadão é visto pelo modelo ao pedir fila. |
| Síntese / embeddings | Indicadores agregados / documentos hipotéticos | Não recebem diretamente o acervo de nomes/contatos da tabela. |

Responses e Chat Model usam **store:false**. Isso limita estado de aplicação; não elimina logs de abuso, cache e outras retenções. A [política oficial da API](https://developers.openai.com/api/docs/guides/your-data) foi reconferida: não treina com os dados por padrão, salvo opção expressa; logs de abuso podem permanecer até 30 dias, com exceções legais/de segurança. ZDR/MAM dependem de elegibilidade e configuração aprovadas, não verificadas na conta do curso.

Na cópia em execução, a configuração foi lida **dentro do próprio processo n8n**, não apenas consultada em um manual: [configuracao-retencao.json](evidencias/configuracao-retencao.json).

| Configuração observada | Valor |
| --- | --- |
| EXECUTIONS_DATA_PRUNE | true |
| EXECUTIONS_DATA_MAX_AGE | 336 horas / 14 dias |
| EXECUTIONS_DATA_PRUNE_MAX_COUNT | 10.000 |
| Dados salvos em sucesso / erro | all / all |
| Salvamento manual | true; também nos sete workflows |
| Buffer da exclusão física | 1 hora |

A poda é assíncrona; não foi aguardada uma exclusão após 14 dias. Os overrides de retenção não estavam definidos no processo observado. O processo original da porta 5678 estava desligado: suas variáveis transitórias históricas não podem ser reconstruídas. A política não foi alterada nesta revisão.

| Local | Conteúdo e duração | Quem pode acessar / limite |
| --- | --- | --- |
| Executions / SQLite | Corpos completos, dados dos nós, chat e respostas, sujeitos à poda | Usuários autorizados, API administrativa e quem obtiver banco/backup. |
| Data tables | Nome/contato/texto/resposta; fila com contato/resumo/sessão; erros técnicos | Sem expurgo automático específico. Erros também podem conter informação sensível. |
| Simple Memory | Até 10 interações por chave, em RAM | Perdida no reinício; sessionId público separa contexto, mas não autentica a titularidade. |
| Simple Vector Store | Seis documentos / 17 trechos, em RAM da instância | Compartilhada; recarga pelo 04. Não inserir documentação privada de cidadãos. |
| Logs | Eventos operacionais; configuração de rotação em 3 arquivos de 10.240 KiB | Rotação por tamanho não é a retenção das Executions. |
| Backups e evidências | Cópias até gestão explícita | Poda não apaga cópias. Histórico e banco/configuração privados não integram o ZIP. |

As evidências do exercício usam dados fictícios. Produção exigiria finalidade/base legal institucional, acesso por função, TLS/rede protegida, identidade de sessão, regras de expurgo/anonimização para tabelas/logs/backups, atendimento aos titulares e contrato/controles do provedor. O trabalho demonstra necessidade, segurança e transparência; não certifica conformidade institucional com a LGPD.

## Melhorias realizadas após a avaliação técnica preliminar

As correções funcionais já comprovadas foram preservadas: recuperação parcial e idempotência; confirmação de fila antes da resposta; validação do contato por Code; revisor com conferências independentes; RAG topK 8 e segunda busca; janela única de 24h; comparação integral da síntese.

Nesta revisão definitiva, **nenhum dos sete JSON foi alterado**. A API confirmou a configuração final publicada. Foram promovidos os resultados comprovados para os arquivos principais, reescrita a conversa oficial com apenas a bateria final, fornecido o esquema exato das tabelas e separado o histórico do ZIP. Cópias antigas permanecem no projeto local, fora do pacote. Não houve commit ou push nesta revisão.

As três imagens exigidas pelo enunciado são capturas reais da versão final — lista de Executions com Error 220 e Success 222, execução 177 da recepção aberta e linha da falha 220 na tabela de falhas — conferidas individualmente em [validacao-capturas.json](evidencias/validacao-capturas.json). As telas e execuções correspondentes estão descritas em [CAPTURAS-COMPLEMENTARES.md](evidencias/CAPTURAS-COMPLEMENTARES.md). Não há desconto por ausência de apresentação oral ou extensões opcionais. [Matriz](MATRIZ-AVALIACAO.md), [avaliação técnica](AUDITORIA-FINAL.md) e [validação do pacote](evidencias/validacao-entrega.json) explicitam qualquer pendência real.
