# Roteiro de apresentação prática — Desafio 02

**Aluno:** Diego Assunção Leite. **Curso:** FIC_DEV — Agentes Inteligentes, SECITECI / Escola Técnica Estadual de Cuiabá. **Professores:** Prof. Dr. Benevid Felix da Silva e Prof. Dr. Robson Gomes de Melo.

Apresentação sugerida: 12 a 15 minutos. O sistema e os documentos de atendimento são uma simulação acadêmica, sem autoridade para representar procedimentos oficiais da SEMA-MT. A demonstração corrigida foi testada em cópia isolada, na porta 5680. Não usar a instalação original para provocar erros durante a apresentação.

## Sequência da demonstração

1. **Problema e objetivo — 1 minuto.** “Um portal pode reenviar pedidos, uma classificação pode errar e uma emergência precisa chegar à equipe. A Central registra protocolo, usa IA para interpretar texto e aplica regras fixas nas consequências críticas.” Mostrar os sete arquivos de workflows e as três tabelas de negócio.
2. **Arquitetura — 2 minutos.** Abrir o diagrama do README e explicar: 01 recebe/classifica/responde; 02 registra fila humana; 03 consulta dados permitidos; 04 carrega seis documentos; 05 conversa com memória e três ferramentas; 06 produz relatório; 07 registra falhas. Indicar as conexões main, ai_languageModel, ai_memory, ai_tool e ai_embedding na interface, sem abrir credenciais.
3. **Recepção — 2 minutos.** Mostrar a regressão de 24 envios: 22 válidas, uma duplicada e uma inválida. Explicar que gabarito.csv é lido pelo teste para conferir, nunca pelo workflow/modelo. Abrir os casos de caminhão, falsa urgência, auto e prompt injection. Mostrar categorias, prioridades, setor, prazo e escalonamento na evidência final.
4. **Recuperação de falha — 2 minutos.** Abrir teste-recuperacao-escalonamento.json: erro 108 após gravar demanda, sem fila; depois execução 112 com mesmo protocolo e zero tokens. Mostrar o caminho de duplicada até consulta da fila e confirmação. Explicar que o portal precisa reenviar após 500. Demonstrar idempotência do 02 sem criar nova linha nem reiniciar o prazo. Não provocar falha novamente no ambiente original.
5. **Revisor — 2 minutos.** Abrir testes-negativos-revisor.md e as execuções 209/210: aprovação de licença e cancelamento de multa retidos. Mostrar o rascunho preservado e a mensagem padrão entregue. No caso 219, o modelo aprovou por simulação, mas o Code bloqueou. No 218, uma resposta correta foi aprovada. Em incêndio, a mensagem segura inclui ligar 193.
6. **Assistente e RAG — 2 minutos.** Exibir um roteiro de documentos seguido de pergunta sobre “esse pedido”, mostrando memória. Demonstrar uma consulta de protocolo e a pergunta “Estou falando com uma pessoa?”. Mostrar taxa não encontrada, recusa de cancelamento e pedido humano com contato fictício. Explicar que topK 8 recupera trechos dos documentos, não o gabarito, e que o Code do 02 valida o contato independentemente do agente.
7. **Relatório, custos e dados — 2 minutos.** Abrir o novo relatório: 33 demandas incluem 11 testes identificados; não chamar isso de lote oficial. Mostrar soma por categoria, 11 filas, 9 retenções provocadas e 1 falha. Explicar o teste que trocou números de categorias e foi barrado. Apresentar 64.488 tokens do lote novo e custo calculado de US$ 0,0198386; chat tem estimativa do n8n, não usage confirmado. Mostrar retenção efetiva e limitações em uma tabela.
8. **Fechamento — 1 minuto.** Mostrar a matriz com 99/100 estimados, o ZIP validado e o ponto visual pendente. Explicar limites: processo único com concorrência 1, memória volátil, sessionId público e política institucional necessária para produção. A nota oficial cabe aos professores.

## Preparação antes da apresentação

- Manter n8n 2.42.5 ativo e os sete workflows publicados, com America/Cuiaba e `N8N_CONCURRENCY_PRODUCTION_LIMIT=1` na instância regular de teste.
- Aguardar a execução de **Ao iniciar o n8n** terminar; a base deve mostrar 17 trechos. Não iniciar chat durante a janela de carregamento.
- Conferir credenciais por nome e referências locais dos sub-workflows; ajustar caminhos 04 e 06 se mudar de máquina. Usar somente dados fictícios e ocultar credenciais/cabeçalhos em gravações.
- Deixar abertos README, matriz, novos resultados, transcrições, testes do revisor e relatório. As tabelas da cópia usam prefixos auditoria_; são separadas das originais.
- Se o navegador permitir, produzir as capturas do [roteiro manual](evidencias/CAPTURAS-COMPLEMENTARES.md) antes da entrega. Os IDs de execução citados pertencem ao ambiente preservado e mudam em uma instalação nova.
- Para não sobrescrever o histórico, usar `python enviar_demandas.py --saida evidencias/minha-execucao/resultado_envio.json` apenas numa bateria preparada com tabelas vazias. Reexecutar em tabela já preenchida retorna duplicadas, como esperado.
- Não executar o teste de modelo inexistente no meio da demonstração principal. Usar a evidência real já coletada. Não fazer push durante a apresentação sem instrução do autor.

## Vinte perguntas possíveis e respostas

**1. Por que usar IA se há várias regras fixas?**  
A IA interpreta linguagem natural: assunto, prioridade, município, resumo e intenção de atendimento humano. O Code define as consequências, como setor, prazo, protocolo e encaminhamento obrigatório. Isso permite aproveitar interpretação sem delegar uma decisão administrativa ao modelo.

**2. O sistema foi programado para acertar essas 24 demandas?**  
Não há regras por id_externo do acervo nos workflows. O gabarito é usado somente pelo script de avaliação, depois da resposta. Demandas novas de teste também foram processadas. Concordância 24/24 nesse conjunto não garante acerto em qualquer texto novo.

**3. Como o contrato trata uma duplicada?**  
Busca id_externo antes da IA, recupera o protocolo e responde HTTP 200 com DUPLICADA. Se houver necessidade humana, verifica se a fila existe e a recupera quando falta. Não cria outra demanda nem repete as três chamadas ao modelo.

**4. Deduplicação e idempotência são a mesma coisa?**  
Deduplicação identifica que a demanda de entrada já foi registrada. Idempotência significa que repetir uma operação mantém o efeito necessário sem criar novas linhas. O 02 busca pelo protocolo e devolve a fila existente, com prazo preservado; isso torna a repetição sequencial segura.

**5. Há garantia contra duas chamadas simultâneas?**  
No ambiente testado, o limite nativo de produção igual a 1 serializou duas requisições públicas: houve um 201 e um 200, com uma demanda e uma fila. Data tables não têm UNIQUE nas chaves de negócio. Chamadas manuais/internas paralelas e várias instâncias não recebem essa garantia.

**6. O que acontece se falhar entre a demanda e a fila humana?**  
A demanda fica pendente, com escalonado=false e sem afirmar conclusão. O workflow 07 registra o erro. No reenvio, o 01 usa o protocolo original, cria somente a fila ausente, confirma a persistência e atualiza a situação. A recuperação 112 foi testada com zero novos tokens.

**7. A demanda é perdida se a OpenAI falhar?**  
Na falha antes do Insert, o corpo fica na execução com erro, mas ainda não há demanda na tabela. Após três tentativas, o HTTP é 500; o portal deve reenviar. Foi testado modelo inexistente e restauração. Não há fila externa durável de entrada nem reenvio automático prometido.

**8. Por que usar três chamadas de modelo?**  
Classificação produz dados estruturados, redação transforma fatos em texto e revisão avalia esse texto. Separar funções permite inspecionar uso de tokens e falhas. A revisão por modelo é complementada pelo Code; não é uma certificação automática de correção.

**9. O que impede a resposta “sua licença foi aprovada”?**  
O prompt proíbe, o modelo revisor avalia e o Code busca decisões/promessas indevidas. No teste 209, a frase foi retida e trocada por mensagem segura. No 219, até um parecer de aprovação forçado foi sobreposto pela conferência determinística.

**10. Como a mensagem padrão mantém transparência?**  
Ela usa protocolo, setor, prazo, necessidade humana, emergência e órgão competente dos fatos disponíveis e informa a natureza automática e o apoio de IA na classificação. O rascunho inseguro fica em resposta_retida. A confirmação humana só aparece depois da fila persistida.

**11. Prompt injection foi totalmente resolvida?**  
Foi tratado o caso do acervo, com texto delimitado e declarado como dado, saída estruturada, restrições e conferências posteriores. São camadas de defesa e testes finitos. Não existe comprovação de resistência universal a toda instrução adversarial.

**12. O que é RAG neste projeto?**  
O 04 transforma os seis documentos em embeddings e 17 trechos. O 05 pesquisa trechos por similaridade e os entrega ao modelo para fundamentar a resposta. Isso não treina o modelo nem garante que todo trecho necessário será recuperado; houve uma omissão real corrigida ampliando topK e permitindo segunda busca.

**13. Por que topK mudou de 4 para 8?**  
A lista de documentos de licenciamento ficou na posição 7 da consulta e não chegou ao agente com topK 4. A primeira tentativa foi preservada. Na pequena base de 17 trechos, oito melhoraram a cobertura do roteiro; isso aumentou o contexto e o consumo estimado do chat. Não se afirma que oito seja o melhor valor para qualquer corpus.

**14. Simple Memory e Simple Vector Store armazenam a mesma coisa?**  
Não. Simple Memory mantém até dez interações por chave de sessão para contexto da conversa. Simple Vector Store mantém vetores dos documentos institucionais. Ambos ficam em RAM: a conversa se perde no reinício e a base é recarregada pelo Startup Trigger.

**15. Como foi testado o isolamento de sessão?**  
Uma sessão A recebeu uma palavra fictícia e conseguiu lembrá-la; a B não a conhecia. Após reinício, A também não lembrava. A separação por chave funcionou, mas o chat público aceita sessionId do cliente: conhecer/reutilizar a mesma chave não equivale a uma identidade autenticada.

**16. Um protocolo permite ver dados pessoais?**  
O 03 retorna somente os campos de situação, setor e datas/prazo permitidos, buscando demandas e fila humana. Nome, contato, resumo e texto não fazem parte da saída. Uma tentativa no chat foi recusada e o retorno da ferramenta foi conferido. Metadados continuam consultáveis por quem souber o protocolo.

**17. Basta pedir contato no prompt?**  
Não. O Code do 02 exige e-mail sintaticamente válido ou telefone plausível, sessão, motivo e resumo para origem ASSISTENTE. O teste com contato inválido foi recusado sem criar fila. Essa validação não prova a posse do telefone ou endereço de e-mail.

**18. Como evitar que a síntese do relatório troque categorias?**  
Os indicadores e as associações são construídos pelo Code em um parágrafo canônico. O texto apresentado pelo modelo precisa corresponder integralmente após normalização de espaços e Unicode. No teste, os valores de duas categorias foram trocados; o fluxo usou a síntese determinística correta, identificada no Markdown.

**19. Quanto custa e quais tokens são realmente medidos?**  
As 22 demandas novas tiveram 57.547 tokens de entrada e 6.941 de saída em usage, total 64.488. Com a tarifa pública verificada, o cálculo dá US$ 0,0198386; mil semelhantes dão aproximadamente US$ 0,90, apenas para recepção. Chat teve 29.090 tokens estimados pelo n8n; embeddings não tiveram usage exposto. A fatura institucional não foi consultada.

**20. store:false elimina a retenção e torna o sistema pronto para produção?**  
Não. A opção limita estado de aplicação no provedor; logs de abuso e outras políticas podem continuar aplicáveis. Na cópia n8n, poda está ativa em 336 horas/10 mil execuções, com salvamento de sucesso, erro e manual. Tabelas, logs e backups têm ciclos próprios. Produção exige decisões institucionais de acesso, finalidade, retenção, autenticação e contrato, além de tratar a concorrência fora do cenário de processo único.

Fontes e números completos: [LEIA-ME, perguntas 3 e 5](LEIA-ME.md), [auditoria](AUDITORIA-FINAL.md), [custos](evidencias/custos-verificados.json) e [evidências](evidencias/).
