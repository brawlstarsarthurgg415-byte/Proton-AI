# Proton IA Beta — Kaggle V1 Beta

Este diretório prepara o runtime multiagente do Proton IA Beta para Kaggle com GPUs NVIDIA T4.

## O que esta versão entrega

- Carrega o modelo `Qwen/Qwen3-4B-Instruct-2507` por padrão.
- Tenta carregar uma réplica em cada GPU disponível (até duas).
- Usa papéis especializados: Diretor, Planejador, Pesquisador, Arquiteto de software, Programador, Designer, Modelador 3D, Desenvolvedor de jogos e Testador QA.
- Divide uma missão em recortes, executa especialistas em paralelo quando há duas GPUs, registra mensagens/handoffs entre agentes e integra os resultados.
- Salva o histórico em `/kaggle/working/proton-data/history.jsonl`.
- Oferece cinco níveis de esforço: Low, Medium, High, Very High e Maximum.

Os agentes usam o mesmo modelo-base com instruções e responsabilidades diferentes. Não são nove modelos independentes nem nove inteligências treinadas separadamente.

## Requisitos

- Kaggle Notebook com Internet ativada para baixar dependências e o modelo.
- Acelerador GPU habilitado.
- PyTorch CUDA fornecido pelo Kaggle.

**Não reinstale PyTorch:** a imagem do Kaggle já fornece uma compilação CUDA. O arquivo `requirements.txt` instala somente as dependências adicionais.

## Instalação no Kaggle

1. Crie ou abra um Kaggle Notebook.
2. Em Notebook options, habilite **Internet** e selecione **GPU** como Accelerator.
3. Se o modelo do teste anterior ainda estiver na memória do kernel, reinicie a sessão do notebook para liberar VRAM.
4. Crie uma célula Python e execute:

```python
import subprocess, sys

repo = "https://github.com/brawlstarsarthurgg415-byte/Proton-AI.git"
branch = "Proton-IA-Kaggle-V1-beta"
folder = "/kaggle/working/Proton-AI"

subprocess.run(
    ["git", "clone", "--depth", "1", "--branch", branch, repo, folder],
    check=True
)

subprocess.run(
    [sys.executable, "-m", "pip", "install", "-q", "-r",
     folder + "/kaggle/requirements.txt"],
    check=True
)

import sys
sys.path.insert(0, folder + "/kaggle")

from proton_kaggle import ProtonRuntime, ProtonTeam

runtime = ProtonRuntime.load(
    model_id="Qwen/Qwen3-4B-Instruct-2507",
    max_gpus=2
)
team = ProtonTeam(runtime)

print(team.status())
```

## Primeiro teste

Execute em outra célula:

```python
report = team.run(
    "Planeje um jogo 2D simples, definindo arquitetura, arte, programação e testes.",
    effort="Low"
)
print(report["final_answer"])
```

Depois que o teste Low funcionar, experimente:

```python
report = team.run(
    "Planeje e desenvolva a arquitetura de um jogo 2D com inventário, crafting e biomas.",
    effort="Maximum"
)
```

## Esforço

| Nível | Recortes máximos | Revisões extras | Paralelismo máximo |
| --- | ---: | ---: | ---: |
| Low | 2 | 0 | 1 |
| Medium | 3 | 1 | 2 |
| High | 5 | 1 | 2 |
| Very High | 7 | 2 | 2 |
| Maximum | 8 | 2 | 2 |

O esforço define limites de planejamento, geração, colaboração e revisão. Não cria processamento ilimitado: o número de recortes, tokens por resposta e trabalhadores paralelos tem limites explícitos.

## GPU e memória

O runtime carrega uma cópia FP16 do modelo em cada GPU com VRAM livre suficiente. Em duas Tesla T4, isso permite até dois especialistas gerarem respostas em paralelo. Cada GPU mantém sua própria cópia do modelo; a VRAM não é combinada em um único espaço.

Se a segunda réplica não puder ser carregada, o sistema continua com a primeira GPU. A memória exigida durante a geração também depende do tamanho do contexto e da resposta.

## Histórico e persistência

Os relatórios são gravados em:

`/kaggle/working/proton-data/history.jsonl`

O armazenamento de uma sessão Kaggle é temporário. Baixe ou copie os artefatos importantes antes de encerrar a sessão. Este runtime ainda não sincroniza o histórico com o Termux.

## Limites desta beta

- O pesquisador não possui navegação web automática nesta etapa.
- O programador ainda não altera arquivos do projeto nem executa comandos.
- O QA faz revisão textual; não afirma que testes foram executados.
- Handoffs entre agentes são limitados para impedir ciclos infinitos.
- O notebook Kaggle não é um servidor permanente. A API autenticada e a ponte segura com o Termux serão etapas posteriores.
- Nenhuma chave, senha ou token deve ser colocado no notebook versionado ou no GitHub.

## Arquivos

- `proton_kaggle.py`: runtime do modelo, equipe e orquestração.
- `requirements.txt`: dependências adicionais, sem substituir o PyTorch do Kaggle.
- `quickstart.py`: instalador/primeiro teste automatizado para o ambiente Kaggle.
