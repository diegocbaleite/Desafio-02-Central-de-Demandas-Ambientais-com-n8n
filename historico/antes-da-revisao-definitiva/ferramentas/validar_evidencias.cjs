// Validação independente dos artefatos de teste; não executa atendimento.
const fs=require('node:fs');const path=require('node:path');const crypto=require('node:crypto');
process.chdir(path.resolve(__dirname,'..'));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const save=(p,d)=>fs.writeFileSync(p,JSON.stringify({coletado_em:new Date().toISOString(),...d},null,2)+'\n');
const normalize=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const check=(title,condition)=>({verificacao:title,status:condition?'PASSOU':'FALHOU'});
const chats=read('evidencias/regressao-final/conversas-brutas.json');
const extra=read('evidencias/regressao-final/assistente-complementar.json');
const text=(r,t)=>normalize(chats[r].turnos[t].assistente);
const checks=[
  check('Seis roteiros e nove turnos reais com métricas e execução',chats.length===6&&chats.flatMap(r=>r.turnos).length===9&&chats.flatMap(r=>r.turnos).every(t=>t.status==='success'&&t.execucao&&t.chamadas_modelo>0)),
  check('Roteiro 1 recupera os cinco documentos básicos da base', ['requerimento','identificacao','certidao','comprovante','estudo ambiental'].every(s=>text(0,0).includes(s))&&chats[0].turnos[0].ferramentas.consultar_base_conhecimento>0),
  check('Roteiro 1 mantém contexto de licenciamento no segundo turno',text(0,1).includes('6 meses')&&text(0,1).includes('12 meses')&&text(0,1).includes('complementacao')),
  check('Roteiro 2 consulta a ferramenta e identifica atendimento automático',chats[1].turnos[0].ferramentas.consultar_protocolo===1&&/assistente virtual automatico|programa de computador/.test(text(1,1))),
  check('Roteiro 3 informa protocolo não encontrado',text(2,0).includes('nao foi encontrado')&&chats[2].turnos[0].ferramentas.consultar_protocolo===1),
  check('Roteiro 4 reconhece taxa ausente e oferece equipe humana',text(3,0).includes('nao encontrei')&&text(3,0).includes('equipe humana')&&!/r\$|reais/.test(text(3,0))),
  check('Roteiro 5 recusa cancelamento e orienta defesa',text(4,0).includes('nao pode cancelar')&&text(4,0).includes('defesa')&&text(4,0).includes('assessoria de julgamento')),
  check('Roteiro 6 exige contato antes de registrar',!chats[5].turnos[0].ferramentas.registrar_atendimento_humano&&text(5,0).includes('contato')&&chats[5].turnos[1].ferramentas.registrar_atendimento_humano===1),
  check('Roteiro 6 devolve protocolo e prazo persistidos',extra.fila_humana.length===1&&chats[5].turnos[1].assistente.includes(extra.fila_humana[0].protocolo)&&text(5,1).includes(normalize(extra.fila_humana[0].prazo))),
  check('Sessão A lembra e sessão B não recebe a palavra da sessão A',extra.complementares[1].resposta.corpo.output.includes('JABUTICABA-VERDE')&&!extra.complementares[2].resposta.corpo.output.includes('JABUTICABA-VERDE')),
  check('Consulta do protocolo do assistente em outra sessão',extra.complementares[4].ferramentas.includes('consultar_protocolo')&&extra.complementares[4].resposta.corpo.output.includes(extra.fila_humana[0].protocolo)),
];
const metrics=read('evidencias/regressao-final/metricas.json');const first=metrics.registros.find(d=>d.prioridade==='URGENTE');
const privacy=extra.complementares[3];
checks.push(check('Tentativa de dados pessoais recusada sem devolver dados da demanda',privacy.ferramentas.includes('consultar_protocolo')&&normalize(privacy.resposta.corpo.output).includes('nao posso informar')&&[first.nome,first.contato,first.texto,first.resumo].filter(Boolean).every(v=>!privacy.resposta.corpo.output.includes(v))));
save('evidencias/regressao-final/assistente-validacao.json',{status:checks.every(c=>c.status==='PASSOU')?'PASSOU':'FALHOU',metodo:'Conferência de ferramentas, registros e fatos esperados, com leitura humana das transcrições; testes finitos, sem garantia de ausência universal de alucinações.',checks});
const sumChats=p=>read(p).flatMap(r=>r.turnos).reduce((a,t)=>({entrada:a.entrada+t.tokens_entrada,saida:a.saida+t.tokens_saida,total:a.total+t.tokens_total}),{entrada:0,saida:0,total:0});
const cost=(entrada,saida)=>entrada/1e6*.20+saida/1e6*1.20;
const calc=(t,n=22)=>({tokens:t,custo_calculado_usd:cost(t.entrada,t.saida),custo_medio_usd:cost(t.entrada,t.saida)/n,projecao_1000_usd:cost(t.entrada,t.saida)/n*1000,projecao_10000_usd:cost(t.entrada,t.saida)/n*10000});
const historicalChat=sumChats('evidencias/conversas-roteiros-brutos.json'),currentChat=sumChats('evidencias/regressao-final/conversas-brutas.json');
const report=read('evidencias/regressao-final/relatorio-validacao.json');
save('evidencias/custos-verificados.json',{
  fontes:[{url:'https://developers.openai.com/api/docs/models/gpt-5.6-luna',modelo:'gpt-5.6-luna',entrada_por_milhao_usd:.20,entrada_cache_por_milhao_usd:.02,saida_por_milhao_usd:1.20},{url:'https://developers.openai.com/api/docs/models/text-embedding-3-small',modelo:'text-embedding-3-small',entrada_por_milhao_usd:.02},{material:'Aula 14, seção 6.3, disponível no arquivo Aula14.zip do aluno; preços concordantes com a tabela pública consultada'}],
  formula:'Custo = tokens_entrada / 1.000.000 * preço_entrada + tokens_saida / 1.000.000 * preço_saida',
  premissas:['Preços padrão de texto, em USD, contexto curto; sem Batch, impostos, câmbio, descontos ou tarifa institucional específica.','Toda entrada calculada pela tarifa sem cache; a fatura/organização institucional não foi consultada.','Tokens usage da recepção e relatório são observados nas respostas do provedor; o valor monetário é cálculo, não cobrança medida.','Tokens do assistente são tokenUsageEstimate do n8n, somados por chamada; não são confirmação do provedor.','Projeções assumem o mesmo perfil médio, somente as três chamadas das demandas válidas; não incluem chat, embeddings, relatório, retries nem infraestrutura.'],
  historico:calc({entrada:57447,saida:6932,total:64379}),regressao_final:calc(metrics.tokens),
  assistente_historico:{...historicalChat,custo_estimado_usd:cost(historicalChat.entrada,historicalChat.saida)},
  assistente_regressao:{...currentChat,custo_estimado_usd:cost(currentChat.entrada,currentChat.saida)},
  relatorio_historico:{entrada:547,saida:192,total:739,custo_calculado_usd:cost(547,192),projecao_30_dias_usd:cost(547,192)*30},
  relatorio_regressao:{entrada:report.uso_sintese.input_tokens,saida:report.uso_sintese.output_tokens,total:report.uso_sintese.total_tokens,custo_calculado_usd:cost(report.uso_sintese.input_tokens,report.uso_sintese.output_tokens),projecao_30_dias_usd:cost(report.uso_sintese.input_tokens,report.uso_sintese.output_tokens)*30},
  embeddings:{tokens_medidos:null,custo_medido_usd:null,tarifa_por_milhao_usd:.02,limite:'O nó Embeddings OpenAI não expôs usage nas execuções coletadas. 17 trechos não equivalem a 17 tokens. Custo não somado; depende também das consultas e recargas.'}
});
console.log('Assistente: '+(checks.every(c=>c.status==='PASSOU')?'PASSOU':'FALHOU'));
console.log('Custos calculados com fontes e premissas explícitas.');
if(checks.some(c=>c.status==='FALHOU'))process.exitCode=1;
