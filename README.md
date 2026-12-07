# 🧠 Proton-AI

![Proton-AI banner](assets/proton-banner.svg)

<p align="center"><strong>Uma inteligência artificial experimental, construída para aprender, organizar conhecimento e evoluir com segurança.</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Rust-n%C3%BAcleo%20nativo-000000?logo=rust&logoColor=white" alt="Rust">
  <img src="https://img.shields.io/badge/C%2B%2B-17-00599C?logo=cplusplus&logoColor=white" alt="C++17">
  <img src="https://img.shields.io/badge/TypeScript-interface-3178C6?logo=typescript" alt="TypeScript">
  <img src="https://img.shields.io/badge/JavaScript-ferramentas-F7DF1E?logo=javascript&logoColor=black" alt="JavaScript">
  <img src="https://img.shields.io/badge/Python-treinamento%20neural-3776AB?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Shell-automa%C3%A7%C3%A3o-4EAA25?logo=gnubash" alt="Shell">
  <img src="https://img.shields.io/badge/Go-utilit%C3%A1rios-00ADD8?logo=go" alt="Go">
  <img src="https://img.shields.io/badge/Java-JVM-ED8B00?logo=openjdk" alt="Java">
  <img src="https://img.shields.io/badge/Ruby-ferramentas-CC342D?logo=ruby" alt="Ruby">
  <img src="https://img.shields.io/badge/PHP-web-777BB4?logo=php" alt="PHP">
  <img src="https://img.shields.io/badge/C%23-.NET-512BD4?logo=dotnet" alt="C#">
  <img src="https://img.shields.io/badge/Swift-adaptador-F05138?logo=swift" alt="Swift">
  <img src="https://img.shields.io/badge/Android-Termux-3DDC84?logo=android" alt="Android Termux">
  <img src="https://img.shields.io/badge/status-em%20desenvolvimento-orange" alt="Em desenvolvimento">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT">
</p>

**Proton-AI** é um projeto aberto para desenvolver uma inteligência artificial própria por etapas. A proposta é ter um núcleo neural próprio, memória local, ferramentas de estudo, agentes auxiliares especializados, interfaces e mecanismos de avaliação e evolução controlada.

> **Importante:** o projeto está em desenvolvimento. Já existe uma primeira base de memória, comandos, currículo offline e componentes em várias linguagens. O treinamento neural próprio foi iniciado como protótipo experimental; isso ainda não significa que exista um assistente inteligente pronto ou comparável a grandes modelos.

## ✨ Visão e recursos

| Recurso | Estado atual |
| --- | --- |
| Memória local de conhecimentos | 🟢 Implementada no protótipo |
| Aprender e consultar anotações | 🟢 Implementado |
| Interface de terminal com comando `proton` | 🟢 Primeira versão em Rust |
| Interface web local | 🟢 Protótipo existente |
| Currículo de estudos offline | 🟢 Implementado |
| Núcleo neural próprio, iniciado com pesos aleatórios | 🟡 Protótipo de treinamento adicionado |
| Corpus inicial de diálogos em português | 🟡 Adicionado; ainda pequeno e experimental |
| Professores auxiliares especializados | 🟡 Primeiros revisores por regras; ainda não são LLMs |
| Treinamento longo e retomada robusta de checkpoints | 🟡 Em desenvolvimento |
| Conjunto de dados amplo, validado e com fontes | 🔴 Ainda necessário |
| Pesquisa automática na Wikipedia com fontes e deduplicação | 🟢 Primeira etapa implementada |
| Pesquisa em documentação técnica e PDFs externos | 🟡 Próxima etapa |
| Atualizações automáticas verificadas, backup e reversão | 🟡 Planejado |
| Interface gráfica completa conectada ao núcleo neural | 🟡 Planejada |

## 🧰 Arquitetura multilíngue

O Proton **não é um projeto somente em Python**. Cada linguagem tem uma responsabilidade. Algumas partes já existem como protótipos e ainda precisam ser conectadas entre si.

| Linguagem | Responsabilidade no projeto | Situação |
| --- | --- | --- |
| **Rust** | Núcleo nativo, CLI `proton`, memória e sessão de estudo | Primeira versão funcional |
| **C++17** | Biblioteca de processamento/tokenização de texto e futuras rotinas de desempenho | Base criada; integração pendente |
| **TypeScript** | Tipos, estado e estrutura da interface | Base criada |
| **JavaScript** | Helpers e comandos da interface | Base criada |
| **Python** | Pesquisa de arquitetura neural, preparação de dados, treinamento e avaliação experimental | Modelo e pipeline inicial adicionados |
| **Shell** | Instalação e automação no Termux/Linux | Scripts criados |
| **Go** | Verificação básica de corpus de treinamento | CLI e teste inicial |
| **Java** | Tokenização Unicode para adaptadores JVM | Protótipo criado |
| **Ruby** | Relatório de estatísticas de corpus | Ferramenta inicial |
| **PHP** | Endpoint HTTP de status somente leitura | Protótipo criado |
| **C#** | Ferramenta de validação de corpus no ecossistema .NET | CLI inicial |
| **Swift** | Tokenização para futuras integrações Apple | Protótipo criado |

A ideia é usar a linguagem mais adequada para cada subsistema, mantendo interfaces claras entre eles. Python é usado agora no experimento de treinamento neural porque o protótipo usa PyTorch; isso não substitui nem elimina Rust, C++, TypeScript, JavaScript, Shell, Go, Java, Ruby, PHP, C# ou Swift.

## 🧩 Arquitetura multilíngue

Cada linguagem tem uma responsabilidade específica. Veja a tabela completa de módulos, entradas, saídas e limites de integração em [docs/ARQUITETURA-MULTILINGUE.md](docs/ARQUITETURA-MULTILINGUE.md).

## 🧠 Como o aprendizado funciona

O Proton separa três coisas diferentes:

1. **Memória:** guarda anotações e permite procurá-las depois. Guardar texto não altera os pesos de uma rede neural.
2. **Treinamento neural:** o núcleo recebe sequências de exemplos, calcula uma perda (*loss*) e atualiza seus próprios pesos por gradiente.
3. **Professores auxiliares:** revisam e ajudam a organizar exemplos. Os primeiros professores deste repositório são verificadores simples por regras; não são modelos de linguagem e não garantem que uma afirmação esteja correta.

O modelo experimental atual é um Transformer pequeno, inicializado do zero e baseado em caracteres. O arquivo `data/conversation-pt.txt` contém diálogos originais em português para começar a expor o modelo a padrões de conversa; `data/starter.txt` acrescenta exemplos gerais. Ambos são pequenos e insuficientes para produzir conversa confiável. O modelo ainda não tem tokenizer BPE nem ajuste de instruções, portanto não espere respostas naturais só por treinar esse corpus. Um modelo útil exige dados diversos e permitidos, validação independente, tokenizer adequado, treinamento e hardware compatíveis.

### Treinamento experimental

Instale Python 3.10 ou superior e as dependências:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

No Windows, ative o ambiente com `.venv\\Scripts\\activate`.

Execute um teste curto:

```bash
proton-train --hours 0.05
```

Ou limite também o número de passos:

```bash
proton-train --hours 0.1 --max-steps 100
```

O treinador começa com pesos aleatórios, usa `data/conversation-pt.txt` por padrão, separa 90% do texto para treino e 10% para validação, mede as duas perdas e grava um checkpoint em `checkpoints/proton-latest.pt`. Agora também aceita `--resume` para continuar um checkpoint compatível e parâmetros para reduzir/aumentar o modelo. O padrão é deliberadamente curto e limitado (até 500 passos ou cerca de 72 segundos), para evitar sessões longas acidentais.

Exemplo de execução controlada:

```bash
proton-train --hours 0.02 --max-steps 100
```

Para continuar um checkpoint compatível:

```bash
proton-train --hours 0.02 --max-steps 100 --resume
```

O checkpoint guarda pesos, estado do otimizador, vocabulário, configuração, passo e métricas. A retomada é recusada se o corpus ou a configuração não corresponderem. O arquivo de validação é uma divisão do mesmo corpus, portanto ainda não é um benchmark independente de conhecimento ou programação.

**Sobre as 15 horas:** esse valor representa um limite de tempo, não uma garantia de inteligência ou qualidade. Antes de uma sessão longa, precisamos ampliar e validar o conjunto de dados, implementar avaliação separada e testar retomada de checkpoints. Não deixe um celular treinando por 15 horas sem supervisão: o aparelho pode aquecer, consumir bateria ou suspender o processo.

## 📱 Instalação do núcleo nativo no Android (Termux)

No Termux:

```bash
pkg install git
git clone https://github.com/brawlstarsarthurgg415-byte/Proton-AI.git
cd Proton-AI
bash scripts/install-termux.sh
```

Depois:

```bash
proton help
proton status
```

O instalador prepara Rust, Clang e CMake, compila o núcleo Rust e instala o comando `proton`.

No Linux, a compilação manual do núcleo Rust é:

```bash
cd native
cargo build --release
./target/release/proton help
```

## 🧰 Onboarding e diagnóstico do projeto

O agente oferece comandos inspirados nos fluxos de projeto do Claude Code:

- `/init`: examina manifestos e a estrutura do workspace, cria `PROTON.md` com instruções editáveis e registra os comandos de validação para o agente. Se o arquivo já existir, pede autorização e cria backup antes de substituir.
- `/doctor`: verifica Python, ferramentas básicas, manifestos de tecnologia, pasta de testes e limites do workspace. É somente leitura: não instala pacotes nem executa scripts do projeto.

Esses comandos já funcionam sem um modelo de linguagem conectado. A geração autônoma de código, subagentes reais, hooks, MCP e sessões retomáveis continuam sendo etapas separadas de implementação.

## 🧭 Planejamento multiagente no terminal

O comando `/task` classifica uma solicitação, calcula um orçamento lógico de recursos e mostra a divisão entre três agentes, três analistas e três sintetizadores:

```text
/task implemente uma ferramenta e prepare os testes
```

Nesta etapa, `/task` **apenas planeja**. Não altera arquivos nem executa código. A conexão de um modelo local capaz de seguir instruções e de um executor com revisão real ainda está em desenvolvimento. Consulte [docs/MULTI_AGENT_ORCHESTRATION.md](docs/MULTI_AGENT_ORCHESTRATION.md).

## 🖥️ Terminal interativo Proton

Execute `proton` para abrir o HUD do agente no terminal. A interface Python inclui lista e leitura de arquivos, busca de texto no workspace, prévia unificada antes de cada gravação, aplicação protegida contra alterações concorrentes, backups versionados, restauração confirmada (`/undo`) e diff do Git e execução confirmada de um conjunto limitado de comandos (`git status/diff/log/branch`, `cargo test/check/build`, `python -m pytest/unittest` e scripts npm selecionados). Os caminhos ficam restritos à pasta de trabalho atual (`PROTON_WORKSPACE` pode definir outra pasta).

Comandos: `/help`, `/status`, `/files`, `/read`, `/find`, `/write`, `/run`, `/diff`, `/undo`, `/ask`, `/learn`, `/list`, `/clear` e `/quit`.

**Limite atual:** com um provedor compatível com chamadas de ferramentas configurado, o modelo já pode escolher leitura, busca e diff, além de propor gravações e comandos. Gravações e execução sempre exigem confirmação explícita. Ainda faltam subagentes paralelos, aplicação de patches contextuais em múltiplos trechos, streaming de respostas e integração mais profunda dos testes. Não há execução irrestrita de terminal.

## 💬 Comandos nativos disponíveis

| Comando | Função |
| --- | --- |
| `proton help` | Mostra a ajuda |
| `proton version` | Mostra a versão |
| `proton status` | Mostra o estado e os dados locais |
| `proton learn "texto"` | Salva uma anotação |
| `proton ask "termos"` | Pesquisa na memória |
| `proton memory` | Lista as anotações |
| `proton study --hours 15` | Inicia uma sessão curricular |

Os dados do núcleo Rust ficam em `data/memory.txt` e `data/study_progress.txt`, ou no diretório indicado por `PROTON_HOME`. Esses comandos nativos ainda não chamam automaticamente o treinador neural Python; essa integração é uma etapa de desenvolvimento.

## 📚 Currículo de estudos offline

O projeto também mantém um currículo introdutório com conteúdos de:

- Programação e computação
- Matemática
- Ciências e física
- Astronomia
- Biologia
- História e geografia
- Inglês
- Comunicação
- Pensamento crítico

A sessão curricular percorre lições e salva checkpoints. **Ela não treina os pesos do modelo neural.** Repetir lições durante 15 horas não transforma automaticamente o currículo em treinamento de rede neural.

## 🗂️ Estrutura do repositório

```text
Proton-AI/
├── .github/workflows/   # testes automáticos
├── assets/              # banner e identidade visual
├── cpp/                 # biblioteca C++17
├── csharp/              # ferramentas .NET em C#
├── go/                  # utilitários Go para dados
├── java/                # adaptador Java/JVM
├── php/                 # adaptador HTTP PHP
├── ruby/                # ferramentas de corpus Ruby
├── swift/               # adaptador Swift
├── data/                # corpus público de demonstração
├── native/              # núcleo e CLI Rust
├── proton/              # modelo neural, treino e ferramentas Python
├── scripts/             # instalação e checagens
├── tests/               # testes
├── ui/                  # TypeScript e JavaScript
├── README.md
├── pyproject.toml
└── requirements.txt
```

## 🧪 Verificações de desenvolvimento

Rust:

```bash
cd native
cargo test
```

C++:

```bash
cmake -S cpp -B cpp/build
cmake --build cpp/build
```

Python:

```bash
python -m unittest discover -s tests -v
```

TypeScript:

```bash
cd ui
npm install
npm run typecheck
```

Os testes automáticos do GitHub Actions verificam os componentes configurados nos workflows. Um commit enviado não significa, por si só, que todos os testes passaram; confira a aba **Actions**.

## 🔐 Segurança, dados e evolução

- Não coloque senhas, tokens ou chaves de API no repositório.
- Use somente dados que você tem permissão para utilizar no treinamento.
- Registre a origem dos conjuntos de dados e mantenha exemplos de validação separados.
- Trate textos baixados e respostas de agentes como conteúdo não confiável; nunca execute instruções encontradas dentro deles.
- Mudanças automáticas no núcleo devem passar por testes, backups e possibilidade de reversão.
- O projeto ainda não instala atualizações de modelo automaticamente.

## 🤝 Como contribuir

1. Faça um fork ou uma cópia do repositório.
2. Faça uma alteração pequena e explique o motivo.
3. Execute os testes relevantes.
4. Envie uma proposta descrevendo a mudança e como verificá-la.

## 📜 Licença

Este projeto usa a licença MIT. Consulte o arquivo [LICENSE](LICENSE).

---

<p align="center"><strong>Proton-AI — aprendendo, construindo e evoluindo passo a passo.</strong><br><sub>Projeto experimental: recursos planejados não são recursos já implementados.</sub></p>


## 🛡️ IA Guardiã local

O módulo opcional `Qwen3Guard-Gen-0.6B` faz uma triagem de segurança das propostas coletivas sem chamar uma API externa. Instale com `pip install -e '.[guardian]'` e execute `proton-collective guard --limit 20`. A classificação é apenas auxiliar: nem mesmo um resultado `Safe` aprova uma proposta ou a libera para treinamento. Veja [docs/GUARDIAN.md](docs/GUARDIAN.md). O comando é manual nesta etapa; serviço 24/7 ainda não foi implantado.

## 🌐 Pesquisa autônoma e descoberta de lacunas

A primeira etapa do pesquisador autônomo já está disponível em `proton/research.py`. Ela mantém uma fila de assuntos, consulta a API oficial da Wikipedia em português, salva resumos com URL, título, revisão, data de coleta e hash, e evita baixar novamente a mesma revisão.

Instale o projeto e use:

```bash
proton-research status
proton-research add "álgebra linear"
proton-research gap "frações" --score 0.35
proton-research run --max-topics 3 --pages 3
```

Uma nota abaixo de 80% pode registrar uma lacuna e aumentar a prioridade daquele tema. O comando `gap` é a ponte inicial para avaliações futuras; a detecção automática de erros nas conversas ainda precisa ser integrada ao avaliador do modelo.

O workflow **Proton autonomous research** também roda diariamente no GitHub Actions e pesquisa até três assuntos pendentes por execução. Os registros são salvos em `data/research-library.jsonl`, com atribuição à Wikipedia e status `unverified_reference`.

**Limites importantes:** esta primeira etapa consulta somente a Wikipedia em português; não lê automaticamente todos os sites, livros ou PDFs. O conteúdo baixado é material de referência não verificado: não é tratado como verdade garantida, não executa instruções encontradas nos textos e não entra automaticamente no treinamento neural. Antes de treinar com uma fonte, é necessário verificar a informação, a licença e a qualidade, e manter exemplos de avaliação separados. Não existe uma forma realista de garantir que uma IA saiba literalmente tudo; o objetivo é ampliar o conhecimento de forma incremental, rastreável e corrigível.

## 🧠 Grupo de agentes e memórias privadas

O Proton mantém uma memória privada do usuário e arquivos de memória separados para cada agente. Os papéis de pesquisa, programação, raciocínio, checagem, revisão e síntese podem receber IDs de modelos independentes pelo 9Router.

Comandos:
```text
/agents
/agents model agent-2 <id-do-modelo>
/agents model agent-2 auto
/knowledge sync
/knowledge status
```

A biblioteca open source baixa documentação oficial de projetos catalogados e com licença permissiva reconhecida; não baixa pesos ou datasets automaticamente. Consulte [docs/AGENT_GROUP_AND_MEMORY.md](docs/AGENT_GROUP_AND_MEMORY.md) para os limites e a arquitetura.

## 💤 Projetos durante a ausência (AFK)

O comando `proton-afk` cria pequenos projetos web offline usando o provedor online configurado. Ele grava tudo exclusivamente em:

```text
~/.local/share/proton/afk-projects/
```

Use:

```bash
proton-afk once       # cria um projeto agora
proton-afk start      # inicia o gerador em segundo plano
proton-afk status     # verifica se o processo continua ativo
proton-afk stop       # encerra o gerador
```

O gerador espera uma hora entre projetos e limita a três por dia. Ele aceita apenas arquivos web/texto pequenos, não executa o que cria e bloqueia vários recursos de rede e execução dinâmica. É necessário manter o 9Router acessível. Android/Termux pode encerrar processos em segundo plano por economia de bateria; portanto, `start` não garante funcionamento contínuo durante todo o período de ausência. Consulte `~/.local/share/proton/afk-projects.log` se algo falhar.

## 🧠 Consulta da memória coletiva

O comando `/ask` agora também tenta sincronizar o feed aprovado do repositório e procurar nele antes de recorrer à pesquisa web. A busca atual é por palavras-chave; ainda não é busca semântica por embeddings. Contribuições continuam passando por revisão: relatos pessoais e declarações de propriedade não viram fatos verificados nem entram no treinamento automaticamente.

A arquitetura segue ideias públicas de bases de conhecimento RAG com rastreabilidade e memória compartilhada, sem copiar pesos ou código de outro projeto: [SAG](https://github.com/Zleap-AI/SAG) e [sqlite-memory](https://github.com/sqliteai/sqlite-memory). A integração atual é uma primeira etapa leve, adequada para testar no Termux; não é ainda o sistema vetorial/semântico completo desses projetos.

## 🌐 Rede coletiva de ensinamentos

O módulo experimental `proton-collective` permite preparar contribuições locais, publicar propostas no GitHub, baixar um feed público aprovado e exportar lições selecionadas para o próximo treinamento neural.

```bash
proton-collective submit "Uma explicação documentada..." --source https://example.org/artigo
proton-collective sync
proton-collective export-training
```

Para publicar uma proposta, revise o arquivo local e configure `PROTON_GITHUB_TOKEN` com um token limitado a este repositório e permissão **Contents: write**. O comando `proton-collective publish ID` envia a proposta para `collective/incoming/`; publicar não significa aprovar.

**Portões de confiança:** verificações locais de privacidade, fonte e duplicidade são heurísticas determinísticas, não outras IAs. Duas avaliações externas distintas podem ser registradas como etapa de revisão, mas ainda exigem curadoria do mantenedor. Só registros explicitamente aprovados em `collective/approved.jsonl`, com `training_eligible: true`, entram no corpus do treinamento do GitHub Actions. Declarações de propriedade de marcas ficam como declarações não verificadas e nunca entram no treino.

O treinador atual modifica pesos PyTorch de um pequeno Transformer de caracteres. O workflow produz um checkpoint como artefato; a instalação automática desse checkpoint nos aparelhos e a integração com revisores de IA independentes ainda não estão implementadas. Consulte [collective/README.md](collective/README.md) para detalhes, privacidade e comandos.

## 🛡️ Proton Authority

A primeira etapa do sistema de cargos, autenticação global, Authenticator (TOTP), sessões e configurações pessoais está documentada em [docs/AUTHORITY.md](docs/AUTHORITY.md). Ela fornece rotas de API; o painel visual, presença online, mensagens globais, recuperação de conta e integração completa com a memória/chat ainda estão em desenvolvimento.


## 🧬 Neuroevolução local (experimental)

O Proton agora inclui uma primeira experiência de neuroevolução Lamarckiana:

- cria uma população de pequenos Transformers com pesos iniciais aleatórios;
- treina cada indivíduo por alguns passos no corpus local;
- classifica os indivíduos por perda em dados de validação separados;
- mantém os melhores e cria descendentes copiando pesos com mutações gaussianas;
- aumenta progressivamente o contexto de 16 para até 64 caracteres;
- salva o melhor checkpoint em `checkpoints/proton-evolved.pt`.

No computador com PyTorch instalado, execute:

```bash
python -m proton.evolve --minutes 5
```

Também existe o workflow **Proton five-minute neuroevolution** em GitHub Actions, que executa cinco minutos em CPU e publica o checkpoint como artefato. No terminal interativo, `/evolve` inicia o treino local de cinco minutos.

**Limitação importante:** o modelo atual é um Transformer de caracteres pequeno, treinado num corpus de demonstração curto. A seleção otimiza previsão de caracteres em validação; isso não equivale a compreensão, raciocínio ou conversa natural. O checkpoint é experimental e ainda não pode ser chamado de IA de ponta. Para conversação de boa qualidade, serão necessários tokenizer subword, corpus muito maior e licenciado, ajuste supervisionado de diálogos, avaliações independentes e hardware adequado. A disponibilidade de PyTorch no Android/Termux também pode impedir o treino e a inferência local.

## 🌐 Proton Control (painel web local)

O branch `feature/proton-control-panel` adiciona um painel local para conversas, seleção de modelo, combos de agentes, esforço de resposta, skills e servidores MCP.

Para testar no Termux:

```bash
git fetch origin
git checkout feature/proton-control-panel
git pull origin feature/proton-control-panel
python -m pip install -e . --no-deps
proton
```

Abra `http://127.0.0.1:8787` no navegador do Android. O painel conecta a servidores MCP via Streamable HTTP, lista as ferramentas e permite executá-las manualmente. Há skills integradas para GitHub, pesquisa, revisão de código, projetos e MCP. A skill GitHub orienta o fluxo, mas as operações reais dependem de um servidor GitHub MCP conectado.

**Limites atuais:** o chat usa o provedor online compatível já configurado; o motor neural offline ainda não está conectado ao painel. Esforço altera as instruções enviadas ao modelo, não garante mais capacidade computacional. Skills Markdown podem ser ativadas após upload; ZIPs permanecem em quarentena. OAuth MCP, execução automática de ferramentas pelo chat e terminal web ainda não estão implementados. Veja [docs/PROTON_CONTROL_PANEL.md](docs/PROTON_CONTROL_PANEL.md).
