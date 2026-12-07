# Arquitetura multiagente do Proton

## Fluxo geral

1. **Classificador de esforço** estima a complexidade da tarefa (níveis 1–5).
2. **Particionador lógico de recursos** atribui limites de CPU, RAM, GPU detectável e paralelismo.
3. **Planejador** cria uma rota explícita, etapas, atribuições e critérios de verificação.
4. **Três agentes executores** trabalham em partes distintas da tarefa.
5. **Três analistas** revisam criticamente os resultados, procurando erros, omissões e riscos.
6. **Três conversadores/sintetizadores** propõem uma resposta coerente e clara.
7. **Auditoria final e testes** verificam requisitos, alterações, regressões e resultados antes de declarar conclusão.

## Particionador: o que significa

O particionador desta primeira versão cria **orçamentos lógicos**, não fatias físicas do hardware. Por exemplo, limita quantos trabalhadores podem rodar em paralelo e calcula tetos de RAM/GPU para orientar os executores. Não configura afinidade de CPU, não reserva VRAM e não controla a agenda do Android. Isso evita prometer controle que o Termux não oferece.

O armazenamento não é distribuído como recurso de computação. Espaço em disco será tratado separadamente por políticas de cache, artefatos e limites de arquivos.

A GPU só recebe orçamento quando o runtime detecta um dispositivo de computação suportado. Uma GPU móvel Android pode não ser exposta como CUDA; nesse caso, o orçamento de GPU é zero e o sistema não finge que ela está disponível.

## Níveis de esforço

- **1 — mínimo:** pergunta simples ou tarefa curta.
- **2 — leve:** pesquisa, comparação ou revisão pequena.
- **3 — moderado:** criação ou alteração de código delimitada.
- **4 — alto:** arquitetura, integração ou mudança em vários arquivos.
- **5 — máximo:** sistema completo, trabalho ponta a ponta ou auditoria ampla.

A estimativa é heurística nesta etapa. Um futuro planejador baseado em modelo poderá sugerir esforço, mas a alocação continuará sujeita a limites de segurança e capacidade real do dispositivo.

## Contratos de trabalhadores

Os nove papéis recebem a tarefa, o plano e os resultados anteriores por meio de um contrato injetável (`Worker`). Isso permite conectar um modelo local depois, sem acoplar o núcleo a um fornecedor específico.

**Importante:** sem um adaptador de modelo, o pipeline só gera o plano e marca `needs_model_adapter`. Não finge que agentes inteligentes executaram a tarefa. O adaptador futuro deverá registrar ferramentas chamadas, arquivos alterados, testes e evidências.

## Revisão e testes

A conclusão futura só deve ser aceita quando:
- os requisitos originais estiverem mapeados para evidências;
- os três agentes entregarem resultados;
- os três analistas registrarem revisões;
- os três sintetizadores entregarem propostas;
- testes relevantes forem executados e seus códigos de saída registrados;
- alterações forem inspecionadas para regressões e segurança.

O pipeline inicial já reserva os papéis e etapas de auditoria, mas a execução real de testes e a revisão semântica dependem da integração do executor de ferramentas e do adaptador de modelo.

## Testes

Execute:

```bash
python -m unittest discover -s tests -p "test_orchestration.py" -v
```

Todos os módulos atuais usam a biblioteca padrão do Python. O detector de GPU tenta consultar PyTorch de forma opcional; sua ausência não impede o planejamento.


## Uso no terminal

No terminal interativo, use `/task <objetivo>` para visualizar o esforço estimado, orçamento lógico e distribuição de papéis. Esse comando não modifica o workspace e não executa os papéis; ele é uma prévia auditável do plano. A implementação pode ser validada com:

```bash
python -m unittest discover -s tests -p "test_orchestration*.py" -v
```
