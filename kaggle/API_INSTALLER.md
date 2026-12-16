# Proton IA Beta — Kaggle API installer

## Executar no Kaggle
1. Abra um notebook Kaggle com Internet habilitada e GPU ativada.
2. Execute numa célula:

```python
%run /kaggle/working/Proton-AI/kaggle/install_kaggle.py
```

Se o repositório ainda não existir, rode antes esta célula:

```python
import subprocess
subprocess.run(["git", "clone", "--depth", "1", "--branch",
 "Proton-IA-Kaggle-V1-beta",
 "https://github.com/brawlstarsarthurgg415-byte/Proton-AI.git",
 "/kaggle/working/Proton-AI"], check=True)
```

Ou execute tudo numa única célula:

```python
import subprocess, sys
repo = "https://github.com/brawlstarsarthurgg415-byte/Proton-AI.git"
subprocess.run(["git", "clone", "--depth", "1", "--branch",
 "Proton-IA-Kaggle-V1-beta", repo, "/kaggle/working/Proton-AI"], check=True)
%run /kaggle/working/Proton-AI/kaggle/install_kaggle.py
```

O instalador baixa dependências sem reinstalar o PyTorch do Kaggle, verifica CUDA,
carrega o Qwen, registra os agentes, gera uma API key aleatória e inicia a API HTTP.

## API
- `GET /health`: verificação básica, sem credencial.
- `GET /v1/status`: status autenticado.
- `POST /v1/mission`: executar missão. JSON: `{"prompt":"...","effort":"Maximum"}`.
- Autenticação: `Authorization: Bearer SUA_API_KEY`.

A chave fica em `/kaggle/working/proton-data/api_key.txt` e é impressa uma vez no início.
Não compartilhe a chave nem faça commit dela.

## Limitação de rede
O servidor escuta na porta 7860 dentro do ambiente Kaggle. Isso **não significa** que
o Termux já consiga alcançá-lo pela internet: o Kaggle não fornece, por padrão, um
endereço público estável para qualquer servidor HTTP iniciado no notebook. A etapa
seguinte é integrar um relay/túnel autenticado e temporário. Não exponha a API sem
autenticação. A sessão Kaggle pode expirar e interromper o serviço.

## Segurança e estado
A API limita corpos JSON a 64 KiB, compara tokens em tempo constante e não oferece
uma rota para executar comandos arbitrários no notebook. Reinicie a sessão Kaggle
se quiser liberar VRAM usada por testes anteriores.
