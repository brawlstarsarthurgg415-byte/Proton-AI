# Proton IA Beta — Termux Receiver

O Termux hospeda o painel local e a ponte HTTP. O Qwen e os nove papéis de agente continuam no Kaggle.

## Instalar
No Termux oficial, execute:
    curl -fsSL https://raw.githubusercontent.com/brawlstarsarthurgg415-byte/Proton-AI/Proton-IA-Kaggle-V1-beta/termux/install.sh -o install-proton.sh
    bash install-proton.sh
    source ~/.bashrc
    proton help

## Configurar
Depois que o relay HTTPS estiver ativo no Kaggle:
    proton connect
    proton start

O comando proton connect pede URL HTTPS e chave sem exibir a chave. A configuração fica em ~/.config/proton/config.json com permissão 0600.

## Comandos
- proton connect — configurar endpoint e credencial.
- proton start — iniciar painel em http://127.0.0.1:8080.
- proton status — estado do receiver local.
- proton logs — últimas linhas do log.
- proton stop — parar o receiver.
- proton update — atualizar a branch beta.

## Segurança e limitações
- O painel escuta somente em 127.0.0.1.
- A chave não fica no HTML nem é enviada ao navegador.
- O endpoint precisa ser HTTPS e a API Kaggle exige Bearer token.
- Esta etapa ainda não cria o relay no Kaggle. Sem relay ativo, o painel abre mas mostra Kaggle desconectado.
- A sessão Kaggle e o endereço de túnel temporário podem expirar.
