# Revisão definitiva para correção acadêmica

**Aluno:** Diego Assunção Leite. **Curso:** FIC_DEV — Agentes Inteligentes, SECITECI / Escola Técnica Estadual de Cuiabá. **Professores:** Prof. Dr. Benevid Felix da Silva e Prof. Dr. Robson Gomes de Melo.

Esta revisão releu o documento original e adotou somente suas sete etapas, entregáveis e seis critérios. A avaliação é dos arquivos e evidências: não há apresentação oral, entrevista, defesa ou exigência de extensão opcional. A nota abaixo é uma estimativa técnica, não a nota oficial dos professores.

## Resultado da revisão

Os arquivos principais foram alinhados à regressão final comprovada. `resultado_envio.json` e `dados/resultado_envio.json` são cópias idênticas do resultado final, com 24 envios e protocolos iniciados em SEMA-20261202-00177. O relatório principal é a saída real da execução 285. `conversas.md` contém somente os seis roteiros finais, com todas as falas e métricas por turno.

Os sete workflows foram novamente conferidos e a API confirmou a correspondência das versões publicadas. **Nenhum JSON de workflow foi alterado nesta revisão**, pois não foi encontrada falha funcional relevante que justificasse mudar o que já foi validado. Não foram criadas novas funcionalidades, extensões ou decisões administrativas automáticas.

## Avaliação pelos critérios originais

| Critério | Pontos | Evidência e justificativa |
| --- | ---: | --- |
| Funcionamento ponta a ponta | 25/25 | 24/24 envios; 22 criações, duplicada 207 com protocolo original e inválida 208. Recuperação parcial comprovada sem novo modelo ou duplicação. |
| Triagem e escalonamento | 20/20 | Sete categorias e três prioridades, quatro urgências encaminhadas, defesa de auto, acusação, pedido humano e texto insuficiente. Caminhão, falsa urgência e injeção tratados; gabarito fora dos modelos. |
| Resposta e revisão | 15/15 | Respostas finais fiéis e transparentes; dez cenários controlados do revisor passaram, inclusive parecer permissivo sobreposto pelo Code. Rascunhos retidos e mensagem padrão preservados. |
| Assistente virtual | 20/20 | Seis roteiros/9 turnos, RAG/memória, identificação automática, protocolos existente/inexistente, taxa ausente, recusa de multa e fila com contato. Consulta por lista branca e isolamento entre chaves testados. |
| Relatório e falhas | 10/10 | Indicadores conciliados por 13 verificações; janela exata de 24h; síntese com valores trocados bloqueada. Falha 220, retries, registro e recuperação. Schedule 18h/Cuiabá publicado, com geração sob demanda permitida pelo enunciado. |
| Documentação e governança | 10/10 | Cinco perguntas, fontes/preços, uso real/estimado, retenção efetiva, importação e resultados alinhados. As três capturas obrigatórias foram substituídas por imagens reais da versão final e conferidas por arquivo e SHA256: lista com Error 220 e Success 222, execução 177 aberta e linha da falha 220. |
| **Estimativa final** | **100/100** | Não há requisito obrigatório pendente. Ressalva menor: na captura 02 os rótulos dos nós ficam pequenos na escala do canvas; o ID#177, o status e a duração estão legíveis, e o conteúdo do retorno dessa execução consta em resultado_envio.json. |

O estado individual das capturas está em [validacao-capturas.json](evidencias/validacao-capturas.json): as três foram salvas manualmente pelo autor a partir da cópia em execução e aprovadas após abertura e inspeção dos PNG. Não há promessa de nota oficial.

## Evidências que sustentam a avaliação

| Verificação | Resultado comprovado | Arquivo |
| --- | --- | --- |
| Acervo original | 24 respostas, 22 válidas, 1 duplicada, 1 inválida; 0 divergências | [resultado_envio.json](resultado_envio.json) |
| Recepção | 4 urgentes, 8 encaminhadas, 0 retidas; 57.547 entrada + 6.941 saída = 64.488 tokens | [Métricas finais](evidencias/regressao-final/metricas.json) |
| Tempos médios | 4,88 s servidor e 4,95 s HTTP, somente as 22 válidas | [Proveniência](evidencias/proveniencia-final.json) |
| Escalonamento parcial | Erro 108, recuperação 112, protocolo original, uma demanda/uma fila, zero novos tokens | [Recuperação](evidencias/teste-recuperacao-escalonamento.json) |
| 02 idempotente | Mesmo protocolo reutiliza fila e prazo; contato inválido não grava fila | [Idempotência](evidencias/teste-idempotencia-escalonamento.json) |
| Concorrência delimitada | Duas requisições simultâneas: 201 e 200, uma demanda e uma fila, produção limitada a 1 | [Concorrência](evidencias/teste-concorrencia.json) |
| Revisor | 10/10, nove violações retidas e uma resposta correta aprovada | [Cenários](evidencias/testes-negativos-revisor.md) |
| Assistente final | Seis roteiros/9 turnos; 29.090 tokens estimados pelo n8n, protocolo humano SEMA-20261202-00270 | [conversas.md](conversas.md), [validação](evidencias/regressao-final/assistente-validacao.json) |
| Consulta e segurança | 403 sem/com chave errada; 422 sem IA em inválidas; lista branca nas consultas | [Segurança](evidencias/auditoria-seguranca.json) |
| Base após recarga/reinício | 17 trechos sem acumular; init 279; memória antiga perdida | [Recarga](evidencias/teste-recarga-base-final.json), [reinício](evidencias/teste-reinicio-base-final.json) |
| Relatório real | Execução 285; 33 demandas, 11 filas, 9 retenções provocadas, 1 falha, 89.069 tokens nas demandas, média 2.699 | [Relatório principal](relatorio-2026-12-02.md), [13 verificações](evidencias/regressao-final/relatorio-validacao.json) |
| Síntese segura | Valores trocados entre categorias causam alternativa determinística correta | [Fidelidade](evidencias/teste-fidelidade-sintese.json) |
| Indisponibilidade | Erro 220 em 17,06 s HTTP; reenvio 222 e duplicada 223 após restaurar modelo | [Provedor](evidencias/teste-falha-provedor-final.json) |
| Sete exports | Tipos/conexões/credenciais/referências conferidos; versões publicadas correspondem | [API final](evidencias/estado-final-n8n.json), [validação estática](evidencias/validacao-entrega.json) |

## Consistência e preservação

O relatório não foi reescrito para esconder testes: 33 = 22 demandas originais + 11 complementares. As 9 retenções são dos cenários inseguros injetados de forma controlada, e a fila tem dois atendimentos do assistente de sessões distintas. A série do gabarito permanece com 22 válidas, oito encaminhamentos e zero retenções. Tokens da síntese/chat não foram somados ao consumo de demandas.

A execução anterior, com 64.379 tokens e média 5,16 s, foi preservada separadamente. Ela não é mais o resultado principal desta entrega. O conteúdo anterior da raiz, as imagens antigas e o ZIP anterior foram copiados para `historico/antes-da-revisao-definitiva/`, com manifesto de hashes. O histórico não foi apagado nem incluído no novo pacote. As fontes dos artefatos promovidos e seus SHA256 estão em proveniencia-final.json.

Não houve nova chamada de IA para produzir estes números. A revisão conferiu os dados já coletados, os cálculos, a configuração publicada, a documentação e os artefatos. Os dados/gabarito/gerador originais e os sete JSON permaneceram inalterados. Os testes anteriores desfavoráveis continuam preservados fora do pacote; não houve ajuste do gabarito.

## Documentação e governança

As cinco perguntas do [LEIA-ME](LEIA-ME.md) distinguem regras e interpretação, divergências, tokens/custo, recuperação e dados/retenção. A tarifa pública de gpt-5.6-luna foi reconferida; custo calculado da recepção: US$ 0,0198386/22 válidas, projeção de US$ 0,90175/1.000 semelhantes. Não é fatura medida. O chat tem estimativa n8n; embeddings não tiveram usage exposto.

A retenção da cópia foi observada no próprio processo: poda ativa, 336 horas/10 mil execuções, salvamento all/all/manual=true. Não se comprovou o ciclo de exclusão de 14 dias nem o contrato institucional do provedor. store:false não elimina logs de abuso. Tabelas, logs e backups não herdam automaticamente a poda de Executions. Acesso por função, expurgo institucional e identidade forte de sessão são limites documentados de produção, sem exigir extensão opcional no exercício.

## Organização da entrega e pendências

O ZIP é montado manualmente pelo autor a partir da lista de [arquivos-entrega.json](ferramentas/arquivos-entrega.json) e contém somente os sete workflows finais, documentos hipotéticos, acervo/gabarito, scripts mínimos de reprodução, resultados, conversas, relatório, cinco respostas e evidências selecionadas. Não inclui histórico redundante, roteiro oral, banco/configuração n8n, .env real, chaves ou arquivos temporários. Materiais completos das aulas e o DOCX dos professores são usados como referência, sem redistribuição no pacote.

O navegador automatizado não estava disponível; por isso as capturas foram obtidas manualmente pelo autor e só foram aprovadas após abertura/inspeção dos arquivos locais. [Procedimento e telas](evidencias/CAPTURAS-COMPLEMENTARES.md).

Checklist oficial: [MATRIZ-AVALIACAO.md](MATRIZ-AVALIACAO.md). Resultado da compactação, inventário e integridade: [validacao-entrega.json](evidencias/validacao-entrega.json). Nenhum commit ou push foi feito nesta revisão definitiva.
