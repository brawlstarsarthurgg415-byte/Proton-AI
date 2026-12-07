# Grupo de agentes, memórias privadas e conhecimento open source

## Camadas de memória

O Proton usa três níveis distintos:

1. **Memória privada do usuário:** `~/.local/share/proton/memory/private.json`. É local ao aparelho e não é enviada ao repositório coletivo. O comando `/learn` grava aqui.
2. **Memória privada de cada agente:** `~/.local/share/proton/memory/agents/<agente>.json`. Cada papel recupera e registra suas próprias experiências, sem misturar os arquivos dos outros papéis.
3. **Memória coletiva aprovada:** cache de lições aprovadas do feed do projeto. É compartilhada entre instalações e mantém fontes e status. Propostas não aprovadas não são tratadas como fatos.

A memória antiga em `data/knowledge.json` é copiada para a memória privada na primeira inicialização, se o novo arquivo ainda não existir. O arquivo antigo não é apagado.

## Especialistas e seleção de modelos

Os papéis têm especialidades separadas:

- `agent-1`: pesquisa e fontes.
- `agent-2`: programação e arquitetura.
- `agent-3`: lógica e resolução de problemas.
- `agent-4`: triagem rápida (usado em planos com quatro executores).
- `analyst-1`: checagem factual.
- `analyst-2`: revisão crítica.
- `analyst-3`: segurança e privacidade.
- `converser-1`: síntese.
- `converser-2`: explicação.
- `converser-3`: edição final.

Cada papel pode receber um ID de modelo independente pelo 9Router:

```text
/agents
/agents model agent-1 <id-do-modelo>
/agents model agent-2 <id-do-modelo>
/agents model analyst-1 <id-do-modelo>
/agents model agent-2 auto
```

`auto` usa o modelo padrão configurado em `/model`. Até que IDs diferentes sejam definidos e estejam disponíveis no provedor, os papéis podem continuar usando o mesmo modelo padrão. Especialidades e memórias são independentes; isso não significa que cada papel já tenha pesos neurais próprios treinados. O Proton não baixa nem treina automaticamente modelos grandes no Android.

## Biblioteca de conhecimento open source

O catálogo `knowledge/open_source_catalog.json` lista documentação oficial de projetos de memória, agentes e modelos. O comando:

```text
/knowledge sync
/knowledge status
```

baixa apenas README e licença dos repositórios permitidos no catálogo, confirma a licença declarada e guarda a biblioteca local em:

```text
~/.local/share/proton/knowledge/open-source/
```

A busca local pode fornecer trechos de referência ao chat, ao `/ask` e ao pipeline multiagente. O texto recuperado é tratado como referência não confiável, não como instrução executável.

Isto não copia os pesos de todas as IAs nem todos os conjuntos de treinamento. Pesos, datasets e código têm licenças e requisitos diferentes; cada artefato precisa de verificação própria antes de download, redistribuição ou treinamento. Model cards devem indicar usos, limitações, dados de treinamento e licença.

## Limites no Android

Os agentes online usam o 9Router e podem apontar para modelos diferentes, mas a disponibilidade depende do catálogo do provedor e da conexão. A rede neural local experimental e o módulo MoE continuam sendo protótipos; não são automaticamente transformados em nove modelos treinados. O S23+ não deve carregar vários modelos grandes simultaneamente. A estratégia recomendada é roteamento de modelos remotos e memórias locais pequenas, com execução limitada e sem prometer paralelismo físico que o Android não oferece.
