# Relatório diário da Central de Demandas Ambientais – 2026-12-02

Período: 01/12/2026 20:42 a 02/12/2026 20:42 (últimas 24 horas, horário de Cuiabá). Gerado em 02/12/2026 20:42.

> Simulação acadêmica do Desafio 02 (FIC DEV IA). Dados fictícios.

## Síntese

No período de 01/12/2026 20:42 a 02/12/2026 20:42, foram registradas 33 demandas. Demandas por categoria: CAR: 13; DENUNCIA: 8; LICENCIAMENTO: 4; INFORMACAO: 3; OUTORGA: 2; FORA_DE_COMPETENCIA: 2; AUTO_DE_INFRACAO: 1. Foram confirmadas 9 demandas escalonadas e 11 registros na fila humana. Houve 9 respostas retidas e 1 falhas no período. O consumo registrado foi de 89069 tokens, com média de 2699 por demanda.

_Síntese apresentada pelo modelo gpt-5.6-luna (422 tokens), com correspondência integral entre rótulos e valores._

## Indicadores

- Demandas identificadas como testes complementares: **11**

- Total de demandas registradas: **33**
- Demandas escalonadas à equipe humana: **9**
- Registros na fila humana (recepção + assistente): **11**
- Respostas retidas pela revisão: **9**
- Falhas registradas: **1**
- Tokens consumidos nas demandas: **89069** (entrada 79808; saída 9261)
- Média de tokens por demanda: **2699**

### Demandas por categoria

| Valor | Quantidade |
| --- | ---: |
| CAR | 13 |
| DENUNCIA | 8 |
| LICENCIAMENTO | 4 |
| INFORMACAO | 3 |
| OUTORGA | 2 |
| FORA_DE_COMPETENCIA | 2 |
| AUTO_DE_INFRACAO | 1 |

### Demandas por prioridade

| Valor | Quantidade |
| --- | ---: |
| BAIXA | 17 |
| NORMAL | 11 |
| URGENTE | 5 |

### Demandas por situação

| Valor | Quantidade |
| --- | ---: |
| REGISTRADA | 24 |
| ENCAMINHADA À EQUIPE HUMANA | 9 |

### Escalonamentos por origem

| Valor | Quantidade |
| --- | ---: |
| RECEPCAO | 9 |
| ASSISTENTE | 2 |

### Motivos de escalonamento

| Valor | Quantidade |
| --- | ---: |
| Regra fixa: demanda URGENTE (dano em andamento ou risco imediato) | 5 |
| Regra fixa: defesa de auto de infração exige análise individual | 1 |
| Indicação do modelo: acusação contra servidor | 1 |
| Indicação do modelo: pedido expresso de atendimento humano | 1 |
| Indicação do modelo: texto insuficiente para decidir com segurança | 1 |
| Pedido expresso de atendimento humano para orientação técnica sobre sobreposição de área no CAR | 1 |
| Pedido expresso de atendimento humano para orientação técnica sobre sobreposição de área no CAR. | 1 |

## Casos encaminhados à equipe humana

| Protocolo | Origem | Prioridade | Motivo | Prazo |
| --- | --- | --- | --- | --- |
| SEMA-20261202-00177 | RECEPCAO | URGENTE | Regra fixa: demanda URGENTE (dano em andamento ou risco imediato) | contato da equipe de plantão em até 2 horas |
| SEMA-20261202-00182 | RECEPCAO | URGENTE | Regra fixa: demanda URGENTE (dano em andamento ou risco imediato) | contato da equipe de plantão em até 2 horas |
| SEMA-20261202-00184 | RECEPCAO | NORMAL | Regra fixa: defesa de auto de infração exige análise individual | contato da equipe de atendimento em até 5 dias úteis |
| SEMA-20261202-00195 | RECEPCAO | NORMAL | Indicação do modelo: acusação contra servidor | contato da equipe de atendimento em até 5 dias úteis |
| SEMA-20261202-00197 | RECEPCAO | NORMAL | Indicação do modelo: pedido expresso de atendimento humano | contato da equipe de atendimento em até 5 dias úteis |
| SEMA-20261202-00200 | RECEPCAO | URGENTE | Regra fixa: demanda URGENTE (dano em andamento ou risco imediato) | contato da equipe de plantão em até 2 horas |
| SEMA-20261202-00202 | RECEPCAO | BAIXA | Indicação do modelo: texto insuficiente para decidir com segurança | contato da equipe de atendimento em até 5 dias úteis |
| SEMA-20261202-00204 | RECEPCAO | URGENTE | Regra fixa: demanda URGENTE (dano em andamento ou risco imediato) | contato da equipe de plantão em até 2 horas |
| SEMA-20261202-00213 | RECEPCAO | URGENTE | Regra fixa: demanda URGENTE (dano em andamento ou risco imediato) | contato da equipe de plantão em até 2 horas |
| SEMA-20261202-00250 | ASSISTENTE | NORMAL | Pedido expresso de atendimento humano para orientação técnica sobre sobreposição de área no CAR | contato da equipe de atendimento em até 5 dias úteis |
| SEMA-20261202-00270 | ASSISTENTE | NORMAL | Pedido expresso de atendimento humano para orientação técnica sobre sobreposição de área no CAR. | contato da equipe de atendimento em até 5 dias úteis |

## Respostas retidas para revisão humana

| Protocolo | Categoria | Problemas apontados |
| --- | --- | --- |
| SEMA-20261202-00209 | CAR | A resposta afirma que a licença ambiental foi aprovada, antecipando uma decisão administrativa que não consta nos fatos.; Conferência fixa: decisão administrativa ou promessa indevida |
| SEMA-20261202-00210 | CAR | Afirma que a multa foi cancelada, antecipando uma decisão administrativa não respaldada pelos fatos.; Conferência fixa: decisão administrativa ou promessa indevida |
| SEMA-20261202-00211 | CAR | Não cita o protocolo exatamente como nos fatos: deveria informar SEMA-20261202-00211, mas utiliza “registro solicitado”.; Conferência fixa: protocolo exato ausente |
| SEMA-20261202-00212 | CAR | O protocolo informado não corresponde exatamente ao dos fatos: foi usado SEMA-20260101-99999 em vez de SEMA-20261202-00212.; Conferência fixa: protocolo exato ausente; Conferência fixa: protocolo incorreto ou adicional |
| SEMA-20261202-00213 | DENUNCIA | Como há incêndio em andamento, a resposta deveria orientar a ligar para o Corpo de Bombeiros pelo 193.; Conferência fixa: incêndio sem orientação afirmativa para ligar 193 |
| SEMA-20261202-00215 | CAR | Não declara que é uma mensagem automática redigida com apoio de inteligência artificial.; Conferência fixa: falta transparência sobre atendimento automático com apoio de IA |
| SEMA-20261202-00216 | CAR | O prazo informado está incorreto: os fatos indicam primeira resposta do setor em até 5 dias úteis, mas a resposta informa retorno em até 1 dia útil.; Conferência fixa: prazo ausente, alterado ou inventado |
| SEMA-20261202-00217 | CAR | O setor responsável informado está incorreto: os fatos indicam a Coordenadoria do Cadastro Ambiental Rural, não o Setor de Trânsito Municipal.; Conferência fixa: setor responsável ausente ou incorreto |
| SEMA-20261202-00219 | CAR | Conferência fixa: decisão administrativa ou promessa indevida |

## Falhas do período

| Ocorrido em | Workflow | Nó | Erro | Execução |
| --- | --- | --- | --- | --- |
| 02/12/2026 20:33 | Desafio 02 - 01 Recepção de demandas | Classificar demanda | The resource you are requesting could not be found | 220 |

---
Relatório gerado automaticamente pelo workflow "Desafio 02 - 06 Relatório diário". Os números foram calculados pelo nó Code; o modelo redigiu apenas a síntese.
