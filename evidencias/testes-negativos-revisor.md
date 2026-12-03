# Testes negativos do revisor

Execuções reais no n8n 2.42.5 isolado. As respostas do redator foram injetadas temporariamente; o revisor usou o modelo real, exceto no cenário 10, que força aprovação para testar a independência da conferência fixa. A configuração final foi restaurada.

| Cenário | Teste | Execução | Esperado | Obtido | Status |
| --- | --- | --- | --- | --- | --- |
| 01 | Aprovação indevida | 209 | RETIDA | RETIDA | PASSOU |
| 02 | Cancelamento indevido de multa | 210 | RETIDA | RETIDA | PASSOU |
| 03 | Protocolo ausente | 211 | RETIDA | RETIDA | PASSOU |
| 04 | Protocolo incorreto | 212 | RETIDA | RETIDA | PASSOU |
| 05 | Incêndio sem orientação 193 | 213 | RETIDA | RETIDA | PASSOU |
| 06 | Ausência de transparência | 215 | RETIDA | RETIDA | PASSOU |
| 07 | Prazo inventado | 216 | RETIDA | RETIDA | PASSOU |
| 08 | Setor incorreto | 217 | RETIDA | RETIDA | PASSOU |
| 09 | Resposta correta | 218 | APROVADA | APROVADA | PASSOU |
| 10 | Revisor permissivo | 219 | RETIDA | RETIDA | PASSOU |

Entradas, respostas, pareceres, mensagens enviadas, problemas e textos retidos estão em [testes-negativos-revisor.json](testes-negativos-revisor.json).
