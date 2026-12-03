"""Valida/compacta artefatos reais. Não executa atendimento, commits ou publicação."""
from __future__ import annotations
import argparse
import ast
import csv
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPORT = 'evidencias/validacao-entrega.json'
ZIP_NAME = 'Desafio-02-Central-de-Demandas-Ambientais-Entrega-Final.zip'


def load(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selected():
    manifest = load('ferramentas/arquivos-entrega.json')
    names = set(manifest['arquivos'])
    for folder in manifest['pastas']:
        names.update(p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob('*') if p.is_file())
    for name in names:
        p = pathlib.PurePosixPath(name)
        if p.is_absolute() or '..' in p.parts or not (ROOT / name).resolve().is_relative_to(ROOT):
            raise RuntimeError('Caminho fora do projeto na lista de entrega.')
        if any(x in p.parts for x in ('historico', '.auditoria-local', '.git', '.vscode', 'node_modules', '__pycache__')):
            raise RuntimeError('Pasta excluída encontrada na lista de entrega.')
        if p.name == '.env' or p.suffix.lower() in ('.db', '.sqlite', '.pem', '.key', '.zip', '.pyc'):
            raise RuntimeError('Arquivo privado/temporário na lista de entrega.')
    return sorted(names)


def local_secrets():
    env = ROOT / '.env'
    found = []
    if env.is_file():
        for line in env.read_text(encoding='utf-8').splitlines():
            match = re.match(r'^\s*([A-Za-z_]\w*)\s*=\s*(.*?)\s*$', line)
            if match and re.search('KEY|TOKEN|SECRET|PASSWORD|CHAVE', match[1], re.I):
                value = match[2].strip('"\x27')
                if len(value) >= 12:
                    found.append(value.encode())
    return found


def inspect_secret(name, content, secrets):
    if any(secret in content for secret in secrets) or re.search(rb'\b(?:sk-(?:proj-|svcacct-)?|ghp_|github_pat_)[A-Za-z0-9_-]{20,}', content):
        raise RuntimeError('Possível segredo encontrado em ' + name)


def validate(names):
    checks = []

    def check(label, value):
        checks.append({'verificacao': label, 'status': 'PASSOU' if value else 'FALHOU'})

    check('Todos os arquivos selecionados existem', all((ROOT / n).is_file() for n in names))
    if any(not (ROOT / n).is_file() for n in names if n != REPORT):
        raise RuntimeError('Arquivo necessário ausente: ' + ', '.join(n for n in names if not (ROOT / n).is_file()))
    secrets = local_secrets()
    for name in names:
        path = ROOT / name
        if not path.is_file():
            continue
        inspect_secret(name, path.read_bytes(), secrets)
        if name.endswith('.json'):
            load(name)
        if name.endswith('.py'):
            ast.parse(path.read_text(encoding='utf-8'), filename=name)
    check('JSON e Python válidos; nenhum segredo local/padrão de chave no conteúdo selecionado', True)
    wf_names = [n for n in names if n.startswith('workflows/') and n.endswith('.json')]
    workflows = [load(n) for n in wf_names]
    ids = {w['id'] for w in workflows}
    check('Exatamente sete workflows finais e IDs distintos', len(workflows) == len(ids) == 7)
    graph, refs, credentials, options, tables = [], [], [], [], set()
    code = []
    input_data = load('dados/demandas.json')
    input_ids = {d['id_externo'] for d in input_data}
    for w in workflows:
        node_names = {n['name'] for n in w['nodes']}
        options.append(w['settings'].get('timezone') == 'America/Cuiaba')
        if not w['name'].startswith('Desafio 02 - 07'):
            refs.append(w['settings'].get('errorWorkflow') in ids)
        for source, types in w['connections'].items():
            graph.append(source in node_names)
            for branches in types.values():
                for branch in branches:
                    graph.extend(c['node'] in node_names for c in branch)
        for n in w['nodes']:
            p = n.get('parameters', {})
            for value in n.get('credentials', {}).values():
                credentials.append(set(value) == {'name'} and bool(value['name']))
            if p.get('workflowId'):
                refs.append(p['workflowId']['value'] in ids)
            if p.get('dataTableId'):
                tables.add(p['dataTableId']['value'])
                options.append(p['dataTableId'].get('mode') == 'name')
            if n['type'] == 'n8n-nodes-base.code':
                code.append(p['jsCode'])
            if n['type'] != 'n8n-nodes-base.stickyNote':
                serialized = json.dumps(p, ensure_ascii=False)
                options.append(not any(x in serialized for x in input_ids))
                options.append(not re.search(r'modelo-inexistente|simulacao-de-teste|AUDITORIA_FALHA_PARCIAL|INJEÇÃO EXCLUSIVA DO TESTE', serialized))
            options.append(not re.search(r'gmail|googleSheets|googleDrive|formTrigger|waitForApproval', n['type'], re.I))
        options.append(not w.get('pinData'))
    check('Grafo e referências entre workflows válidos', all(graph) and all(refs))
    check('Credenciais finais somente por nome', bool(credentials) and all(credentials))
    check('Somente demandas, escalonamentos e falhas por nome', tables == {'demandas', 'escalonamentos', 'falhas'})
    check('Fuso correto, sem regras por ID, pinData, falhas temporárias ou extensões opcionais', all(options))
    node = shutil.which('node')
    if not node:
        raise RuntimeError('Node.js é necessário para conferir a sintaxe dos nós Code; use o runtime da instalação n8n.')
    result = subprocess.run([node, '-e', 'const vm=require("node:vm"),fs=require("node:fs");for(const s of JSON.parse(fs.readFileSync(0,"utf8")))new vm.Script("(async function(){\\n"+s+"\\n})");'],
                            input=json.dumps(code), text=True, capture_output=True, cwd=ROOT)
    check('Sintaxe JavaScript de todos os nós Code', result.returncode == 0)
    provenance = load('evidencias/proveniencia-final.json')
    check('Sete JSON e acervo original preservados conforme hashes registrados', all(sha(ROOT / f['arquivo']) == f['sha256'] for f in provenance['workflows'] + provenance['acervo_original']))
    check('Resultados oficiais promovidos idênticos às fontes comprovadas', all(sha(ROOT / f['arquivo']) == f['sha256'] for f in provenance['promovidos']))
    rows = load('resultado_envio.json')
    check('Resultado da raiz e dados/resultado_envio.json idênticos', (ROOT / 'resultado_envio.json').read_bytes() == (ROOT / 'dados/resultado_envio.json').read_bytes())
    with (ROOT / 'dados/gabarito.csv').open(encoding='utf-8', newline='') as f:
        expected = list(csv.DictReader(f))
    good = len(rows) == len(expected) == 24
    previous = {}
    for r, e, d in zip(rows, expected, input_data):
        good = good and r['id_externo'] == d['id_externo'] and not r['divergencias']
        if e['envio'] == 'invalida':
            good = good and r['http'] == 422
        elif e['envio'] == 'duplicada':
            good = good and r['http'] == 200 and r['resposta']['situacao'] == 'DUPLICADA' and r['resposta']['protocolo'] == previous[r['id_externo']]
        else:
            a = r['resposta']
            good = good and r['http'] == 201 and a['categoria'] == e['categoria'] and a['prioridade'] == e['prioridade'] and isinstance(a['escalonado'], bool) and a['escalonado'] == (e['escalonar'] == 'sim')
            good = good and all(isinstance(a.get(k), str) and a[k].strip() for k in ('protocolo', 'situacao', 'resposta'))
            previous[r['id_externo']] = a['protocolo']
    check('24 envios reconciliados novamente com gabarito, protocolo da duplicada e contratos HTTP', good)
    m = load('evidencias/regressao-final/metricas.json')
    tokens = {k: sum(e['tokens'][k] for e in m['execucoes']) for k in ('entrada', 'saida', 'total')}
    check('Uso de tokens por execução e por demanda reconciliado', tokens == m['tokens'] == {'entrada': 57547, 'saida': 6941, 'total': 64488} and all(sum(r['tokens_' + k] for r in m['registros']) == tokens[k] for k in tokens))
    check('22 válidas, 4 urgências, 8 encaminhamentos e 0 retenções no acervo', len(m['registros']) == 22 and sum(r['prioridade'] == 'URGENTE' for r in m['registros']) == 4 and sum(r['escalonado'] for r in m['registros']) == 8 and not any(r['resultado_revisao'] == 'RETIDA' for r in m['registros']))
    chats = load('evidencias/regressao-final/conversas-brutas.json')
    turns = [t for c in chats for t in c['turnos']]
    check('Seis roteiros, nove turnos e total estimado do chat coerente', len(chats) == 6 and len(turns) == 9 and sum(t['tokens_total'] for t in turns) == 29090 and all(t['execucao'] in (ROOT / 'conversas.md').read_text(encoding='utf-8') for t in turns))
    rv = load('evidencias/regressao-final/relatorio-validacao.json')
    k = rv['indicadores']
    check('Indicadores do relatório conciliados e séries de testes identificadas', k['total_demandas'] == 33 and k['demandas_de_teste'] == 11 and k['total_escalonamentos'] == 11 and len(k['respostas_retidas']) == 9 and k['total_falhas'] == 1 and k['tokens_total'] == k['tokens_entrada'] + k['tokens_saida'] == 89069 and k['media_tokens_por_demanda'] == round(k['tokens_total'] / k['total_demandas']) and all(sum(k[field].values()) == 33 for field in ('por_categoria', 'por_prioridade', 'por_situacao')))
    test_names = ['teste-recuperacao-escalonamento.json', 'teste-idempotencia-escalonamento.json', 'teste-concorrencia.json', 'testes-negativos-revisor.json', 'teste-falha-provedor-final.json', 'teste-recarga-base-final.json', 'teste-reinicio-base-final.json', 'teste-fidelidade-sintese.json', 'auditoria-seguranca.json', 'estado-final-n8n.json', 'regressao-final/metricas.json', 'regressao-final/assistente-validacao.json', 'regressao-final/relatorio-validacao.json']
    check('Todos os conjuntos finais de testes reais têm status PASSOU', all(load('evidencias/' + n)['status'] == 'PASSOU' for n in test_names))
    cost = load('evidencias/custos-verificados.json')['regressao_final']
    check('Custo estimado oficial corresponde aos tokens e preços declarados', abs(cost['custo_calculado_usd'] - (.20 * 57547 + 1.20 * 6941) / 1e6) < 1e-12)
    schema = load('dados/esquema-data-tables.json')['tables']
    check('Esquema completo de 29/11/6 colunas das três tabelas', {t['name']: len(t['columns']) for t in schema} == {'demandas': 29, 'escalonamentos': 11, 'falhas': 6})
    broken = []
    name_set = set(names)
    for name in names:
        if not name.endswith('.md'):
            continue
        text = (ROOT / name).read_text(encoding='utf-8')
        for target in re.findall(r'!?\[[^\]]+\]\(([^)]+)\)', text):
            target = target.strip('<>').split('#')[0]
            if not target or re.match(r'^[a-z]+:|^/', target, re.I):
                continue
            p = (ROOT / name).parent.joinpath(target).resolve()
            relative = p.relative_to(ROOT).as_posix()
            if relative not in name_set and not any(n.startswith(relative.rstrip('/') + '/') for n in names):
                broken.append(name + ' -> ' + target)
    check('Links locais da documentação existem também no pacote limpo', not broken)
    captures = load('evidencias/validacao-capturas.json')
    approved = [c for c in captures['capturas'] if c['status'] == 'APROVADA' and sha(ROOT / c['arquivo']) == c['sha256']]
    report = {'verificado_em': datetime.now(timezone.utc).isoformat(),
              'status': 'PASSOU' if all(c['status'] == 'PASSOU' for c in checks) and len(approved) == 3 else 'VALIDADO_COM_PENDENCIA_VISUAL' if all(c['status'] == 'PASSOU' for c in checks) else 'FALHOU',
              'metodo': 'Conferência estática, reconciliação dos resultados reais preservados e inspeção visual separada. Não constitui nova execução de IA.',
              'checks': checks, 'links_ausentes': broken, 'capturas_aprovadas': len(approved), 'capturas_exigidas': 3,
              'pronto_para_correcao_completa': all(c['status'] == 'PASSOU' for c in checks) and len(approved) == 3,
              'nota_tecnica_estimativa': {'funcionamento': 25, 'triagem': 20, 'resposta': 15, 'assistente': 20, 'relatorio_falhas': 10, 'documentacao_governanca': 10 if len(approved) == 3 else 9, 'total': 100 if len(approved) == 3 else 99},
              'arquivos_selecionados': names,
              'sha256_conteudo': {n: sha(ROOT / n) for n in names if n != REPORT},
              'zip': {'nome': ZIP_NAME, 'status': 'AGUARDANDO COMPACTACAO NESTA VALIDACAO'}}
    (ROOT / REPORT).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return report


def package(names, report):
    folder = ROOT / 'entrega-final'
    folder.mkdir(exist_ok=True)
    existing = {p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()}
    if existing - set(names):
        raise RuntimeError('A pasta entrega-final contém arquivos fora da lista. Preserve-os separadamente antes de compactar; nada foi apagado.')
    for name in names:
        dest = folder / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    target = ROOT / ZIP_NAME

    def build():
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in names:
                z.write(folder / name, name)

    def inspect():
        with zipfile.ZipFile(target) as z:
            if sorted(z.namelist()) != names or z.testzip() is not None:
                raise RuntimeError('Inventário/CRC inválido no ZIP.')
            for name in names:
                b = z.read(name)
                if hashlib.sha256(b).hexdigest() != sha(ROOT / name) or b != (folder / name).read_bytes():
                    raise RuntimeError('Conteúdo compactado diferente da fonte: ' + name)
                inspect_secret(name, b, local_secrets())
                if name.endswith('.json'):
                    json.loads(b.decode('utf-8'))

    build()
    inspect()
    report['zip'] = {'nome': ZIP_NAME, 'status': 'PASSOU', 'arquivos': len(names), 'crc': 'PASSOU', 'comparacao_sha256_com_fontes_e_pasta': 'PASSOU', 'scan_de_segredos': 'PASSOU', 'historico_incluido': False, 'roteiro_oral_incluido': False}
    (ROOT / REPORT).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    shutil.copyfile(ROOT / REPORT, folder / REPORT)
    build()
    inspect()
    return {'arquivo': str(target), 'pasta': str(folder), 'arquivos': len(names), 'bytes': target.stat().st_size, 'sha256': sha(target)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--validar', action='store_true', help='Conferir arquivos sem compactar (padrão).')
    parser.add_argument('--compactar', action='store_true', help='Montar entrega-final e gerar o ZIP; não apaga histórico.')
    args = parser.parse_args()
    names = selected()
    report = validate(names)
    failed = [c for c in report['checks'] if c['status'] == 'FALHOU']
    if failed:
        print(json.dumps({'status': 'FALHOU', 'checks': failed, 'links_ausentes': report['links_ausentes']}, ensure_ascii=False, indent=2))
        raise SystemExit(1)
    result = {'status': report['status'], 'verificacoes': len(report['checks']), 'capturas_aprovadas': report['capturas_aprovadas']}
    if args.compactar:
        result.update(package(names, report))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()
