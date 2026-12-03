# Três capturas obrigatórias da entrega

O enunciado exige: lista de Executions, uma execução da recepção aberta e tabela de falhas com o erro provocado. Não exige apresentação oral ou os seis prints complementares anteriormente sugeridos.

As imagens são capturas reais, salvas manualmente pelo usuário e abertas para inspeção. Não foram redesenhadas, compostas ou geradas por IA. O [registro da inspeção](validacao-capturas.json) vincula cada aprovação ao SHA256 do PNG entregue. Imagens históricas ficam no backup local fora do ZIP e não devem ser tratadas como comprovação da versão final.

## 1. Lista de Executions

Abra `http://127.0.0.1:5680`. Na tela **Overview**, clique em **Executions** e filtre por **Desafio 02 - 01 Recepção de demandas**. Deixe visíveis **220 / Error** e **222 / Success**. A imagem deve mostrar o nome do workflow, status, horário, duração e ID.

Salve em:

`C:\Users\Diego\Downloads\Desafio-02-Central-de-Demandas-Ambientais\evidencias\01-lista-executions.png`

A captura da lista foi conferida: falha 220 e sucesso 222 estão legíveis, sem credenciais. Os cartões agregados do Overview (por exemplo, 72 execuções) contam o ambiente e os testes; não são o número de demandas do acervo, que permanece 24 envios/22 válidas.

## 2. Execução da recepção aberta

Abra [a execução 177](http://127.0.0.1:5680/workflow/XJqrriGbAy2HyV46/executions/177). No topo, confirme **ID#177** e sucesso. Essa é uma demanda válida do lote final, com as três chamadas IA e fila humana confirmada. A execução 228 é um teste de recusa de entrada inválida e não demonstra esse caminho completo.

Aumente o zoom com **+** no canto inferior esquerdo. Abra **Montar contrato de retorno** com dois cliques e mostre **OUTPUT**, preferencialmente JSON ou tabela legível. Deve ser possível ler `SEMA-20261202-00177`, categoria DENUNCIA, prioridade URGENTE e escalonado=true. O retorno inclui a orientação 193 e a declaração automática com apoio de IA. Mantenha visível o ID da execução ou faça a captura da execução aberta com seu painel de dados. Não é necessário reduzir o zoom até caber todo o canvas se isso tornar as letras ilegíveis.

Salve em:

`C:\Users\Diego\Downloads\Desafio-02-Central-de-Demandas-Ambientais\evidencias\02-execucao-recepcao.png`

## 3. Tabela com a falha provocada

Volte a **Overview → Data tables** e abra **auditoria_regressao_falhas**. Esse nome identifica a tabela real da cópia de testes; os exports de produção continuam usando **falhas**.

Mostre a linha cuja coluna **execucao** é **220**, contendo:

- workflow: Desafio 02 - 01 Recepção de demandas;
- no: Classificar demanda;
- erro: The resource you are requesting could not be found;
- ocorrido_em: horário da falha, correspondente à noite de 02/12/2026 local;
- execucao: 220.

O horário ISO UTC pode aparecer como 03/12/2026 na tabela. Isso corresponde ao dia 02 no fuso America/Cuiaba. A coluna url_execucao pode permanecer visível; não contém a chave de autenticação. Ajuste a largura das colunas para ler a mensagem.

Salve em:

`C:\Users\Diego\Downloads\Desafio-02-Central-de-Demandas-Ambientais\evidencias\03-tabela-falhas.png`

## Como salvar no Windows

Pressione **Windows + Shift + S**, selecione a região da tela, clique na notificação da Ferramenta de Captura e use Salvar como **PNG**. Use os nomes exatos, sem duplicar a extensão `.png`. Os arquivos antigos já foram preservados em `historico/antes-da-revisao-definitiva/evidencias/`; substitua somente os três PNG da pasta evidencias de trabalho.

Capture a interface n8n, sem abrir Credentials, `.env`, cabeçalhos com chaves ou diálogos de senha. Depois de substituir, a inspeção precisa ser refeita antes de marcar a captura como concluída e remontar o ZIP.

**Estado final:** as três capturas foram substituídas pelas versões finais e aprovadas em [validacao-capturas.json](validacao-capturas.json). A captura 02 mostra a execução 177 aberta com ID, status e duração legíveis; os rótulos dos nós ficam pequenos na escala do canvas, e o retorno dessa execução consta em `resultado_envio.json`. A tabela de falhas exibe `ocorrido_em` já no fuso -04:00 (20:33:47 de 02/12/2026).

## Acesso automatizado e limites

A API n8n foi acessada e confirmou os sete workflows publicados. O controle de navegador retornou inventário vazio (`apps: [], browsers: []`) e o controle nativo retornou “Computer Use native pipe is unavailable … os error 2”. Por isso o usuário realizou as capturas. A impossibilidade de automatizar a interface não foi usada para inventar imagem ou declarar uma captura inexistente como pronta.

Os links e IDs acima pertencem à cópia preservada em **5680**. Em uma instalação nova, consulte as execuções que você próprio gerou; seus IDs serão diferentes.
