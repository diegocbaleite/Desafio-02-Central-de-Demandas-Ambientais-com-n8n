# Auditoria final — Desafio 02

**Discente:** Diego Assunção Leite. **Curso:** FIC_DEV, módulo Agentes Inteligentes, SECITECI / Escola Técnica Estadual de Cuiabá. **Professores:** Prof. Dr. Benevid Felix da Silva e Prof. Dr. Robson Gomes de Melo.

Esta é uma avaliação técnica independente do projeto e das evidências, não a nota oficial dos professores. O material do exercício é uma simulação acadêmica com dados fictícios. A identificação institucional existente foi mantida; a auditoria não atribui ao autor ou à ferramenta títulos acadêmicos que não foram comprovados.

## Resultado e avaliação

**Estimativa técnica final: 99/100 (9,9/10), ante 97/100 preliminares.** Os requisitos funcionais testados passaram. Foi reservado um ponto em documentação/evidências pela legibilidade limitada da captura geral histórica e pela ausência das novas capturas reais, para as quais há procedimento manual. Não foi atribuída nota máxima com base apenas na intenção de completar essas telas.

| Critério original | Antes | Agora / máximo | Fundamentação e limites |
| --- | ---: | ---: | --- |
| Funcionamento ponta a ponta | 24 | 25/25 | 24/24 envios conferidos; 22 válidas, duplicada com protocolo original e inválida 422. Recuperação parcial sem novo modelo e sem duplicação. Concorrência testada somente com limite nativo 1 em instância regular. |
| Triagem e escalonamento | 20 | 20/20 | Sete categorias, quatro urgências encaminhadas, defesa de auto, acusação, pedido humano e texto insuficiente; armadilhas do lote conferidas. 02 valida contato por código e reutiliza protocolo existente. |
| Resposta e revisão | 14 | 15/15 | Dez cenários reais controlados: nove violações retidas, uma resposta correta aprovada; aprovação permissiva do modelo não sobrepõe regra fixa. Mensagem padrão com transparência e fatos; encaminhamento só é afirmado após confirmação. Regex e modelo não constituem garantia universal sobre todo texto possível. |
| Assistente virtual | 20 | 20/20 | Seis roteiros, nove turnos, ferramentas e métricas por turno, memória, consulta existente/inexistente, ausência de taxa, recusa de multa e fila com contato. Isolamento de chaves e privacidade testados; base recarregada após reinício. sessionId público não autentica titularidade. |
| Relatório e falhas | 10 | 10/10 | 13 verificações do relatório contra tabelas; troca semântica de números bloqueada; janela exata de 24h. Modelo inexistente: 500, retries, falha registrada e reenvio seguro. Schedule 18h publicado/configurado; teste do relatório via gatilho sob demanda, como permite o enunciado. |
| Documentação e governança | 9 | 9/10 | Cinco perguntas atualizadas, tarifas verificadas, snapshot efetivo de retenção, histórico e ZIP verificados, matriz e roteiro. Novas capturas dependem de execução manual; imagem geral antiga tem baixo detalhe. Fatura/contrato institucional e variáveis históricas do processo original não foram acessados. |
| **Total** | **97** | **99/100** | Ver rastreabilidade requisito a requisito em [MATRIZ-AVALIACAO.md](MATRIZ-AVALIACAO.md). |

As limitações de escala e governança são explicitadas de acordo com o escopo acadêmico. Não foi implementada nenhuma extensão opcional, contador sequencial, integração Google ou decisão administrativa automatizada.

## Alterações e preservação

Foram corrigidos os workflows **01, 02, 03, 05 e 06**. Os JSON 04 e 07 foram auditados e testados com a implementação existente. A lógica de negócio continua nos nós n8n.

- **01:** validação de tipos/tamanhos/data, recuperação de demanda existente antes do modelo, persistência pendente, confirmação da fila, conferências de protocolo/IA/193/decisão/setor/prazo/órgão e contrato HTTP.
- **02:** validação determinística das entradas e do contato do assistente, busca antes do Insert, reutilização da fila e retorno confirmado sem mudar prazo existente.
- **03:** preserva lista branca e informa pendência quando falta a fila; não transforma intenção em encaminhamento concluído.
- **05:** topK 8 e segunda busca específica antes de declarar ausência. A busca anterior omitiu conteúdo existente, comprovando a necessidade da alteração.
- **06:** único instante para a janela de 24 horas; contagem explícita de testes; comparação integral da síntese com associações corretas de indicadores e alternativa determinística identificada.
- **Auxiliares:** enviar_demandas.py passou a aceitar --saida e conferir protocolo original; conversar_assistente.py correlaciona sessão, mensagem e execução recente; auditar_n8n.cjs e validar_evidencias.cjs somente executam/coletam/verificam testes.
- **Documentação:** README, LEIA-ME, GUIA-DIDATICO e conversas atualizados; matriz, roteiro, instruções de captura, custos e evidências novas adicionados. .gitignore exclui a cópia privada e o ZIP.

Antes das alterações, foram preservados 40 arquivos com hashes em [manifesto histórico](historico/2026-12-03-antes-da-auditoria/manifesto.json). Também foi feita cópia SQLite consistente do ambiente original, mantida somente em .auditoria-local, com a configuração de cifragem necessária para a cópia de testes. Essa pasta contém material sensível, está ignorada pelo Git e **não integra o ZIP**. A instalação original `C:/Users/Diego/.n8n` não recebeu essas alterações.

Os testes usaram o n8n **2.42.5** instalado, servidor na porta **5680**, gpt-5.6-luna e text-embedding-3-small, com America/Cuiaba. Cada bateria integral usou três tabelas novas na cópia; as tabelas originais e os registros anteriores foram preservados. Wrappers de teste serviram apenas para invocar sub-workflows e inspecionar a base; não foram exportados como workflows de entrega.

## Evidências e medições

| Verificação | Resultado real | Evidência |
| --- | --- | --- |
| Regressão do acervo original | 24/24; 22 HTTP 201, um 200, um 422; 8 encaminhamentos; 0 respostas retidas | [Resultados](evidencias/regressao-final/resultado_envio.json), [métricas](evidencias/regressao-final/metricas.json) |
| Tokens das 22 novas demandas | 57.547 entrada + 6.941 saída = 64.488; média 2.931; duração média 4,88 s | [usage coletado por execução](evidencias/regressao-final/metricas.json) |
| Histórico oficial | 57.447 + 6.932 = 64.379; média 2.926; 5,16 s, inalterado | [Métricas históricas](evidencias/metricas-recepcao-execucao-oficial.json) |
| Recuperação e idempotência | Falha 108; recuperação 112; protocolo original; uma linha por tabela; 0 novos tokens; prazo do 02 preservado | [Recuperação](evidencias/teste-recuperacao-escalonamento.json), [idempotência](evidencias/teste-idempotencia-escalonamento.json) |
| Concorrência | Duas requisições simultâneas: 201 e 200, mesmo protocolo, um conjunto de chamadas IA | [Concorrência e condições](evidencias/teste-concorrencia.json) |
| Revisor | 10/10 cenários; nove retenções provocadas e um texto correto aprovado | [Tabela](evidencias/testes-negativos-revisor.md), [dados completos](evidencias/testes-negativos-revisor.json) |
| Assistente | Seis roteiros/9 turnos, 29.090 tokens estimados pelo n8n; 12 verificações passaram | [Transcrições](conversas.md), [validação](evidencias/regressao-final/assistente-validacao.json) |
| Privacidade/entrada | Chaves ausente/incorreta 403; cinco tipos de entrada 422 sem IA; consultas com lista branca | [Segurança](evidencias/auditoria-seguranca.json) |
| Recarga e reinício | Duas cargas mantêm 17 trechos; init 279 recarrega 17; assistente consulta a base; memória antiga se perde | [Recarga](evidencias/teste-recarga-base-final.json), [reinício](evidencias/teste-reinicio-base-final.json) |
| Relatório | 33 demandas = 22 originais + 11 testes; 11 filas; 9 retenções provocadas; 1 falha; 89.069 tokens de demandas; 422 tokens na síntese | [Markdown](evidencias/regressao-final/relatorio-2026-12-02.md), [13 verificações](evidencias/regressao-final/relatorio-validacao.json) |
| Fidelidade da síntese | Valores trocados entre categorias substituídos por síntese determinística correta | [Teste semântico](evidencias/teste-fidelidade-sintese.json) |
| Falha do provedor | Execução 220: 500 em 17,06 s; registro pelo 07; restauração 201 e repetição 200 sem duplicar | [Teste completo](evidencias/teste-falha-provedor-final.json) |

O relatório novo tem 9 filas de recepção: 8 do acervo e uma do teste negativo de incêndio. As outras 2 filas são das duas tentativas do roteiro do assistente. São sessões diferentes, não duplicação do mesmo protocolo. As nove retenções são deliberadas dos testes negativos, não erros no acervo de 22 demandas. Os testes de recuperação/concor­rência ficaram na primeira família de tabelas da cópia, fora desse relatório.

Os timestamps dos JSON são UTC; os protocolos/relatórios usam America/Cuiaba. A coleta iniciada em 03/12 UTC corresponde à noite de 02/12 local. O nome do backup identifica a organização desta auditoria; não altera os timestamps das execuções.

## Resultados anteriores e problemas encontrados durante a auditoria

Não foram descartados resultados desfavoráveis. [Primeira regressão](evidencias/regressao-auditoria-primeira/) manteve 24/24 na triagem, mas reteve dois textos corretos por comparação literal de nomes. A normalização foi ajustada, e o revisor foi novamente testado com os dez cenários. A [primeira tentativa do assistente](evidencias/assistente-auditoria-primeira/nota.md) omitiu uma lista existente; topK e busca foram corrigidos e os seis roteiros repetidos.

O primeiro cenário de resposta correta do revisor omitia um rodapé obrigatório; a rejeição foi correta e a fixture foi completada, com tentativa preservada em testes-revisor-primeira-tentativa.json. O coletor inicial de tokens também encontrou execuções antigas com os mesmos IDs de entrada: a delimitação por IDs de execução foi corrigida e o total da primeira bateria recalculado somente sobre suas 24 execuções; a regressão final já usou essa delimitação. A primeira verificação matemática do relatório detectou uma diferença de 28 ms entre duas avaliações de $now; passou após usar um instante único. A primeira sondagem de reinício precedeu o término da recarga e correlacionou uma execução antiga; o coletor passou a exigir init posterior ao início do processo. Não foi alterado gabarito nem acervo para obter concordância.

## Custos, dados e limites

Os custos e a governança completos estão nas perguntas 3 e 5 do [LEIA-ME](LEIA-ME.md), com [cálculos reproduzíveis](evidencias/custos-verificados.json) e [configuração efetiva sanitizada](evidencias/configuracao-retencao.json). Custo das 22 novas demandas: US$ 0,0198386 pela tarifa pública consultada; projeções de US$ 0,90175/1.000 ou US$ 9,01755/10.000 demandas semelhantes, sem chat/embeddings/retries/infraestrutura. Não foi acessada a fatura.

As condições de corrida permanecem para chamadas internas/manuais paralelas e várias instâncias. O limite nativo precisa ser mantido na implantação de processo único. A recuperação depende de reenvio. A memória é volátil; sessionId não é autenticação. Prazos de dias úteis ignoram feriados. A consulta pública exibe metadados por protocolo, sem prova de titularidade. Retenção em tabelas, logs e backups precisa de política institucional para produção; store:false não elimina toda retenção do provedor.

As capturas complementares não foram feitas, pois o navegador de controle estava indisponível. Veja [inspeção e roteiro manual](evidencias/CAPTURAS-COMPLEMENTARES.md). Os JSON dos testes reais sustentam a conclusão funcional. Esse ponto impede considerar a apresentação visual final completamente pronta nesta auditoria.

## Entrega e checklist

- [x] Sete workflows JSON finais, conexões e referências conferidas, sem respostas simuladas ou modelos de falha.
- [x] Três tabelas de negócio; dados e gabarito originais preservados.
- [x] resultado_envio.json histórico e novo resultado em pasta separada.
- [x] Relatório histórico e novo relatório com testes identificados.
- [x] Seis roteiros e evidências por turno, testes de falha, revisor, privacidade e recuperação.
- [x] LEIA-ME com cinco respostas, guia, matriz, roteiro e histórico com hashes.
- [x] ZIP validado sem .env, credenciais, banco local, backup sensível ou extensão opcional; veja [validação](evidencias/validacao-entrega.json).
- [ ] Capturas complementares reais e aproximação da visão geral: procedimento manual documentado.

Arquivo de entrega: **Desafio-02-Central-de-Demandas-Ambientais-Entrega-Final.zip**, na raiz do projeto. Nenhum commit ou push foi realizado. Os arquivos finais foram testados na cópia isolada; para executar a versão corrigida na instalação original, importe/publice os sete JSON com credenciais e referências locais, conforme o LEIA-ME.
