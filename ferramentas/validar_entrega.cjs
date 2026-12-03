// Verifica os artefatos locais. Não faz commit, push nem executa atendimento.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm'),cp=require('node:child_process');
const {DatabaseSync}=require('node:sqlite');
const root=path.resolve(__dirname,'..');process.chdir(root);
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const checks=[];const check=(title,condition,details)=>checks.push({verificacao:title,status:condition?'PASSOU':'FALHOU',...(details?{detalhes:details}:{})});
const roots=['workflows','dados','documentos','evidencias','ferramentas','historico'];
const rootFiles=fs.readdirSync('.',{withFileTypes:true}).filter(d=>d.isFile()&&(/\.(?:md|py|json)$/i.test(d.name)||['.gitignore','.env.example'].includes(d.name))).map(d=>d.name);
const walk=p=>fs.readdirSync(p,{withFileTypes:true}).flatMap(d=>d.isDirectory()?walk(p+'/'+d.name):d.isFile()?[p+'/'+d.name]:[]);
let files=[...rootFiles,...roots.flatMap(walk)].filter(p=>p!=='evidencias/validacao-entrega.json'&&!/__pycache__|\.pyc$/i.test(p));
const forbidden=files.filter(p=>/(?:^|\/)(?:\.git|\.auditoria-local|\.n8n|\.vscode|node_modules)(?:\/|$)|\.(?:sqlite|db|pem|key|zip)$|(?:^|\/)\.env(?:$|\.(?!example$))|(?:^|\/)config$/i.test(p));
check('Lista de entrega sem ambiente privado, banco, .env real ou backup sensível',forbidden.length===0,forbidden.length?forbidden:undefined);
const secrets=[];
for(const l of fs.readFileSync('.env','utf8').split(/\r?\n/)){const m=l.match(/^\s*([A-Za-z_][\w]*)\s*=\s*(.*?)\s*$/);if(m&&/(?:KEY|TOKEN|SECRET|PASSWORD|CHAVE)/i.test(m[1])){const value=m[2].replace(/^["']|["']$/g,'');if(value.length>=12)secrets.push(value);}}
const leaks=[];const invalidJson=[];
for(const f of files){const b=fs.readFileSync(f);if(secrets.some(s=>b.includes(Buffer.from(s)))||/\b(?:sk-(?:proj-|svcacct-)?|ghp_|github_pat_)[A-Za-z0-9_-]{20,}/.test(b.toString('utf8')))leaks.push(f);if(f.endsWith('.json')){try{JSON.parse(b.toString('utf8'));}catch{invalidJson.push(f);}}}
check('Nenhum valor de segredo local nem padrão de chave encontrado nos arquivos de entrega',leaks.length===0,leaks.length?leaks:undefined);
check('Todos os JSON da entrega são sintaticamente válidos',invalidJson.length===0,invalidJson.length?invalidJson:undefined);
const python=process.env.PYTHON_AUDITORIA||(fs.existsSync('C:/Users/Diego/AppData/Local/Python/pythoncore-3.14-64/python.exe')?'C:/Users/Diego/AppData/Local/Python/pythoncore-3.14-64/python.exe':'python');
const syntax=cp.spawnSync(python,['-c','import ast,sys,pathlib; [ast.parse(pathlib.Path(p).read_text(encoding="utf-8"),filename=p) for p in sys.argv[1:]]',...files.filter(f=>f.endsWith('.py'))],{encoding:'utf8'});
check('Sintaxe dos scripts Python, incluindo originais preservados, válida',syntax.status===0);
const wfFiles=fs.readdirSync('workflows').filter(p=>p.endsWith('.json')).sort();const workflows=wfFiles.map(p=>read('workflows/'+p));const ids=new Set(workflows.map(w=>w.id));
check('Exatamente sete workflows finais com IDs distintos',wfFiles.length===7&&ids.size===7);
let codeCount=0;const codeErrors=[],graphErrors=[],references=[],credentialErrors=[],simulationErrors=[],dataTables=new Set();
const inputIds=read('dados/demandas.json').map(d=>d.id_externo);
for(const w of workflows){const names=new Set(w.nodes.map(n=>n.name));
  for(const n of w.nodes){
    if(n.type==='n8n-nodes-base.code'){codeCount++;try{new vm.Script('(async function(){\n'+n.parameters.jsCode+'\n})');}catch{codeErrors.push(w.name+' / '+n.name);}}
    for(const ref of Object.values(n.credentials||{}))if(!ref.name||ref.id||Object.keys(ref).some(k=>!['name'].includes(k)))credentialErrors.push(w.name+' / '+n.name);
    if(n.parameters.dataTableId)dataTables.add(n.parameters.dataTableId.value);
    const ref=n.parameters.workflowId?.value;if(ref&&!ids.has(ref))references.push(w.name+' / '+n.name);
    const serialized=JSON.stringify(n.parameters);
    if(/modelo-inexistente|simulacao-de-teste|AUDITORIA_FALHA_PARCIAL|INJEÇÃO EXCLUSIVA DO TESTE/.test(serialized))simulationErrors.push(w.name+' / '+n.name);
    if(n.type!=='n8n-nodes-base.stickyNote'&&inputIds.some(id=>serialized.includes(id)))simulationErrors.push(w.name+' / identificador do acervo incorporado em '+n.name);
  }
  for(const [source,types]of Object.entries(w.connections)){if(!names.has(source))graphErrors.push(w.name+' / '+source);for(const branches of Object.values(types))for(const branch of branches)for(const c of branch)if(!names.has(c.node))graphErrors.push(w.name+' / '+c.node);}
  if(w.settings.errorWorkflow&&!ids.has(w.settings.errorWorkflow))references.push(w.name+' / Error workflow');
  if(w.pinData&&Object.keys(w.pinData).length)simulationErrors.push(w.name+' / pinData');
}
check('Nós Code compilam em JavaScript',codeErrors.length===0,{quantidade:codeCount,erros:codeErrors});
check('Conexões têm origem e destino presentes no mesmo workflow',graphErrors.length===0,graphErrors.length?graphErrors:undefined);
check('Sub-workflows e Error workflows referem-se ao conjunto final',references.length===0,references.length?references:undefined);
check('Credenciais finais somente por nome, sem ID ou chave',credentialErrors.length===0,credentialErrors.length?credentialErrors:undefined);
check('Somente as três Data tables de negócio nos exports finais',[...dataTables].sort().join('|')==='demandas|escalonamentos|falhas',{tabelas:[...dataTables].sort()});
check('Sem configurações de falha, respostas simuladas, pinData ou regras por ID do acervo',simulationErrors.length===0,simulationErrors.length?simulationErrors:undefined);
const optional=/gmail|googleSheets|googleDrive|formTrigger|waitForApproval/i;
check('Sem nós de extensões opcionais',workflows.every(w=>w.nodes.every(n=>!optional.test(n.type))));
check('Fuso America/Cuiaba nos sete workflows',workflows.every(w=>w.settings.timezone==='America/Cuiaba'));
const schedule=workflows[5].nodes.find(n=>n.type==='n8n-nodes-base.scheduleTrigger');
check('Schedule diário às 18h',schedule?.parameters.rule.interval.some(i=>i.field==='days'&&i.triggerAtHour===18));
const apiNodes=workflows.flatMap(w=>w.nodes).filter(n=>n.type==='@n8n/n8n-nodes-langchain.openAi'||n.type==='@n8n/n8n-nodes-langchain.lmChatOpenAi');
check('Modelo gpt-5.6-luna e store false nos nós de texto',apiNodes.length>=5&&apiNodes.every(n=>(n.parameters.modelId?.value||n.parameters.model?.value||n.parameters.model)==='gpt-5.6-luna'&&(n.parameters.options.store===false||JSON.parse(n.parameters.options.extraBody||'{}').store===false)));
check('Embeddings text-embedding-3-small compatíveis nos workflows 04 e 05',[workflows[3],workflows[4]].every(w=>w.nodes.some(n=>n.type.includes('embeddingsOpenAi')&&n.parameters.model==='text-embedding-3-small')));
const historical=read('historico/2026-12-03-antes-da-auditoria/manifesto.json');const historicalErrors=historical.arquivos.filter(a=>!fs.existsSync('historico/2026-12-03-antes-da-auditoria/'+a.arquivo)||hash(fs.readFileSync('historico/2026-12-03-antes-da-auditoria/'+a.arquivo))!==a.sha256).map(a=>a.arquivo);
check('Quarenta originais preservados integralmente no backup prévio',historical.arquivos.length===40&&historicalErrors.length===0,historicalErrors.length?historicalErrors:undefined);
const unchanged=historical.arquivos.filter(a=>/^(dados\/|documentos\/|gerar_dados\.py$|resultado_envio\.json$|relatorio-)/.test(a.arquivo));
check('Acervo, gabarito, gerador e resultados históricos originais inalterados',unchanged.every(a=>hash(fs.readFileSync(a.arquivo))===a.sha256),{arquivos:unchanged.map(a=>a.arquivo)});
const gitHead=cp.execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();check('HEAD permanece no commit anterior à auditoria, sem novo commit',gitHead===historical.commit,{commit:gitHead});
const finalEvidence=['teste-recuperacao-escalonamento.json','teste-idempotencia-escalonamento.json','teste-concorrencia.json','testes-negativos-revisor.json','teste-falha-provedor-final.json','teste-recarga-base-final.json','teste-reinicio-base-final.json','teste-fidelidade-sintese.json','auditoria-seguranca.json','estado-final-n8n.json','encerramento-testes.json','regressao-final/metricas.json','regressao-final/assistente-validacao.json','regressao-final/relatorio-validacao.json'];
check('Todos os conjuntos finais de testes registram PASSOU',finalEvidence.every(f=>read('evidencias/'+f).status==='PASSOU'),{evidencias:finalEvidence});
const broken=[];for(const f of files.filter(f=>f.endsWith('.md')&&!f.startsWith('historico/'))){const content=fs.readFileSync(f,'utf8');for(const m of content.matchAll(/!?\[[^\]]+\]\(([^)]+)\)/g)){const target=m[1].replace(/^<|>$/g,'').split('#')[0];if(!target||/^[a-z]+:|^\//i.test(target))continue;if(!fs.existsSync(path.resolve(path.dirname(f),target)))broken.push(f+' -> '+target);}}
check('Links Markdown locais da documentação atual resolvem',broken.length===0,broken.length?broken:undefined);
let originalDatabase;
try{const taskSource=new DatabaseSync('C:/Users/Diego/.n8n/database.sqlite',{readOnly:true});const taskCopy=new DatabaseSync('.auditoria-local/base-preservada.sqlite',{readOnly:true});
  const tables=taskCopy.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").all().map(x=>x.name);const different=[];
  for(const t of tables){const query='SELECT * FROM "'+t.replaceAll('"','""')+'" ORDER BY rowid';let a,b;try{a=taskSource.prepare(query).all();b=taskCopy.prepare(query).all();}catch{a=taskSource.prepare('SELECT * FROM "'+t+'"').all();b=taskCopy.prepare('SELECT * FROM "'+t+'"').all();}if(hash(JSON.stringify(a))!==hash(JSON.stringify(b)))different.push(t);}
  originalDatabase={comparacao_logica:'Todas as tabelas do banco original comparadas à cópia consistente prévia, sem imprimir conteúdo',tabelas:tables.length,inalterado:different.length===0};taskSource.close();taskCopy.close();check('Banco original permanece logicamente igual ao backup prévio',different.length===0,{tabelas_comparadas:tables.length,tabelas_diferentes:different});
}catch(e){check('Comparação lógica do banco original disponível',false,{erro_generico:e.code||e.name});}
const status=checks.every(c=>c.status==='PASSOU')?'PASSOU':'FALHOU';
const report={coletado_em:new Date().toISOString(),status,checks,workflows_finais:wfFiles,arquivos_para_zip:files.sort(),banco_original:originalDatabase,
  limitacoes:['Capturas complementares reais pendentes; procedimento manual documentado.','Publicação/importação real testada na cópia local com referências remapeadas; credenciais e caminhos precisam ser selecionados em outra instalação.'],
  zip:{nome:'Desafio-02-Central-de-Demandas-Ambientais-Entrega-Final.zip',validacao:'A validação do conteúdo compactado é completada pelo empacotador após esta verificação.'}};
fs.writeFileSync('evidencias/validacao-entrega.json',JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({status,verificacoes:checks.length,arquivos:files.length,falhas:checks.filter(c=>c.status==='FALHOU')},null,2));
if(status!=='PASSOU')process.exitCode=1;
