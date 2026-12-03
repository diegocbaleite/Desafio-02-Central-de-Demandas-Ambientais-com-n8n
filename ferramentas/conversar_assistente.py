# ============================================================
# Desafio 02 – Central de Demandas Ambientais com n8n
# Script AUXILIAR DE TESTE (não contém lógica de negócio), no mesmo
# padrão do conversa_clara.py da Aula 16: envia as falas de cada roteiro
# ao chat hospedado PUBLICADO do assistente e, para cada turno, lê a
# execução correspondente pela API pública do n8n para registrar as
# ferramentas acionadas, as chamadas ao modelo, o tempo e os tokens.
# Requisitos: pip install httpx python-dotenv
# Uso: python ferramentas/conversar_assistente.py roteiros.json saida.json
# ============================================================
import json
import os
import sys
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent          # pasta do projeto
load_dotenv(BASE / ".env")                              # clone independente; preserva o ambiente
load_dotenv(BASE.parents[2] / ".env")                    # compatibilidade com o curso

N8N = os.environ.get("N8N_URL", "http://127.0.0.1:5678")
CHAT = f"{N8N}/webhook/desafio02-assistente-central/chat"
NOME_WORKFLOW = "Desafio 02 - 05 Assistente da Central"
FERRAMENTAS = ("consultar_base_conhecimento", "consultar_protocolo", "registrar_atendimento_humano")
api = httpx.Client(base_url=f"{N8N}/api/v1", timeout=60, headers={"X-N8N-API-KEY": os.environ["N8N_API_KEY"]})


def id_do_workflow() -> str:
    r = api.get("/workflows", params={"limit": 250})
    r.raise_for_status()
    return next(w["id"] for w in r.json()["data"] if w["name"] == NOME_WORKFLOW)


def ultima_execucao(workflow_id: str, depois_de: str | None, sessao: str, fala: str) -> dict:
    """Correlaciona a execução pela sessão e pela fala, sem confundir outros visitantes."""
    ex = None
    for _ in range(20):
        r = api.get("/executions", params={"workflowId": workflow_id, "limit": 100, "includeData": "true"})
        r.raise_for_status()
        for candidata in r.json().get("data", []):
            if not candidata.get("stoppedAt") or (depois_de and int(candidata["id"]) <= int(depois_de)):
                continue
            run = candidata.get("data", {}).get("resultData", {}).get("runData", {})
            gatilhos = run.get("When chat message received", [])
            if not gatilhos:
                continue
            entrada = gatilhos[0].get("data", {}).get("main", [[{}]])[0][0].get("json", {})
            if entrada.get("sessionId") == sessao and entrada.get("chatInput") == fala:
                ex = candidata
                break
        if ex is not None:
            break
        time.sleep(0.5)
    if ex is None:
        raise RuntimeError("Execução correspondente à sessão e à fala não encontrada; métricas não atribuídas")
    run = ex["data"]["resultData"]["runData"]
    ferramentas = {nome: len(run[nome]) for nome in FERRAMENTAS if nome in run}
    chamadas, entrada, saida, total, origem = 0, 0, 0, 0, set()
    for rodada in run.get("OpenAI Chat Model", []):
        chamadas += 1
        j = rodada.get("data", {}).get("ai_languageModel", [[{}]])[0][0].get("json", {})
        uso = j.get("tokenUsage") or {}
        if uso:
            origem.add("tokenUsage (provedor)")
        else:
            uso = j.get("tokenUsageEstimate") or {}
            origem.add("tokenUsageEstimate (estimativa do n8n)")
        entrada += uso.get("promptTokens", 0)
        saida += uso.get("completionTokens", 0)
        total += uso.get("totalTokens", 0)
    from datetime import datetime
    dur = (datetime.fromisoformat(ex["stoppedAt"].replace("Z", "+00:00"))
           - datetime.fromisoformat(ex["startedAt"].replace("Z", "+00:00"))).total_seconds()
    return {"execucao": ex["id"], "status": ex["status"], "duracao_execucao_s": round(dur, 2),
            "ferramentas": ferramentas, "chamadas_modelo": chamadas, "tokens_entrada": entrada,
            "tokens_saida": saida, "tokens_total": total, "fonte_tokens": sorted(origem)}


def main() -> None:
    roteiros = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    wid = id_do_workflow()
    ultima = None
    resultado = []
    with httpx.Client(timeout=180) as cliente:
        for rot in roteiros:
            print(f"\n===== {rot['roteiro']} (sessão {rot['sessao']}) =====")
            turnos = []
            for fala in rot["falas"]:
                inicio = time.perf_counter()
                r = cliente.post(CHAT, json={"action": "sendMessage", "sessionId": rot["sessao"], "chatInput": fala})
                r.raise_for_status()
                segundos = round(time.perf_counter() - inicio, 2)
                resposta = r.json().get("output", r.text)
                info = ultima_execucao(wid, ultima, rot["sessao"], fala)
                ultima = info["execucao"]
                turnos.append({"cidadao": fala, "assistente": resposta, "tempo_resposta_s": segundos, **info})
                print(f"\nCidadão: {fala}\nAssistente: {resposta}\n  [{segundos} s | exec {info['execucao']} | "
                      f"ferramentas {info['ferramentas'] or 'nenhuma'} | {info['chamadas_modelo']} chamadas | "
                      f"{info['tokens_total']} tokens]")
            resultado.append({**rot, "turnos": turnos})
    Path(sys.argv[2]).write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
