# Inspeção visual e capturas complementares

As três imagens históricas foram abertas e inspecionadas visualmente nesta auditoria. São capturas reais do projeto. Não foram produzidas imagens artificiais.

| Arquivo | Constatação | Limite |
| --- | --- | --- |
| 01-lista-executions.png | Lista de execuções do n8n, incluindo o erro histórico 87 | Evidência histórica, não dos testes atuais |
| 02-execucao-recepcao.png | Workflow de recepção e execução 105 visíveis | Zoom distante; a topologia é visível, mas os detalhes dos nós exigem aproximação |
| 03-tabela-falhas.png | Data table de falhas com a falha provocada | Evidência histórica |

Não foram observadas chaves nas imagens. As capturas mostram a instalação e dados fictícios do exercício, não comprovam os novos testes por si sós.

O controle de navegador retornou inventário sem navegadores e erro “Browser is not available: iab”. Assim, as novas capturas dependem de intervenção manual. Isso não impediu as chamadas HTTP reais e a coleta das execuções pela API do n8n.

Para capturar, abra a cópia isolada em `http://127.0.0.1:5680`, entre com a conta local e use Executions/Data tables. Não exponha a tela de credenciais, o arquivo .env ou os cabeçalhos de autenticação.

| Nome sugerido | Tela e ação | Conferência na tela |
| --- | --- | --- |
| 04-recuperacao-escalonamento.png | Workflow 01, execução 112; abra Contexto da demanda e Confirmar encaminhamento | Protocolo SEMA-20261202-00108; recuperação sem executar os três nós de IA |
| 05-revisor-bloqueando-aprovacao.png | Workflow 01, execução 209, nó Conferir revisão e montar registro | resultado_revisao=RETIDA e resposta_retida com aprovação indevida |
| 06-revisor-bloqueando-cancelamento.png | Workflow 01, execução 210, mesmo nó | Cancelamento retido e problemas identificados |
| 07-resposta-padrao.png | Workflow 01, execução 213, resposta enviada | Protocolo, setor, prazo, 193 e declaração de IA |
| 08-teste-idempotencia.png | Tabela auditoria_escalonamentos, filtre SEMA-20261202-00108 | Uma única linha, prazo-limite preservado no reenvio; confira JSON do teste |
| 09-resultado-final-demandas.png | Execuções 177–208 e tabela auditoria_regressao_demandas | Filtre os 22 IDs originais; não conte as 11 demandas AUDITORIA como série oficial |

Use zoom suficiente para ler os campos e mantenha o identificador da execução visível. Os IDs acima pertencem à cópia isolada e podem mudar se o ambiente for recriado. Depois, compare cada imagem aos JSON correspondentes antes de anexá-la à entrega.

A primeira sondagem de reinício consultou a base antes da conclusão do Startup Trigger e correlacionou uma execução antiga. Está preservada em teste-reinicio-base-primeira-sondagem.json. O coletor foi ajustado para aguardar a execução do init posterior ao início do processo; a evidência final usa a execução 279 e confirma 17 trechos. A espera de prontidão é necessária após reiniciar o servidor.
