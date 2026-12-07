# 9Router Proxy opcional

O Proton pode usar um servidor 9Router que exponha a API compatível com OpenAI
(`/v1/chat/completions`). O provedor é opcional: sem configuração, o Proton
continua no modo local.

## Configuração

Na primeira execução do terminal, escolha se deseja habilitar o 9Router.
Também é possível configurar ou alterar depois:

```text
/online setup
/online test
/online status
/online off
```

O padrão é `http://127.0.0.1:20128/v1`, adequado quando o 9Router está
rodando no mesmo aparelho. Se estiver em outro dispositivo, informe o endereço
alcançável na rede local e a porta configurada no 9Router. O modelo padrão é
`auto`; escolha um modelo que o seu servidor 9Router realmente disponibilize.

A chave é solicitada sem eco no terminal e gravada em
`~/.config/proton/providers.json` com permissão de arquivo `0600` quando
o sistema oferece suporte. Esse arquivo contém segredo em texto local: não o
envie ao GitHub, não o compartilhe e não o inclua em backups públicos.

## Como o modo híbrido funciona

- Os três slots `agent-1` a `agent-3` tentam usar o checkpoint local experimental.
- Os três analistas e os três sintetizadores usam o 9Router.
- Se a inferência local não estiver disponível, os três slots de execução usam
  fallback para o 9Router.
- Cada etapa roda em paralelo com limite máximo de três chamadas simultâneas,
  para reduzir espera sem sobrecarregar o telefone ou o proxy.

O checkpoint local atual é um modelo experimental pequeno; não equivale a um
LLM de programação de alta qualidade. Os nove papéis são chamadas de trabalho
coordenadas pelo Proton, não nove modelos diferentes obrigatórios.

## Limites e segurança

O adaptador envia o objetivo e o contexto da etapa ao endpoint configurado.
A chamada de teste também consome uma requisição do modelo. As respostas são
texto não confiável: não são executadas automaticamente. As ferramentas de
arquivo e terminal continuam sujeitas às confirmações já existentes no Proton.

O adaptador implementa chamadas de chat compatíveis com OpenAI. Ele não instala,
inicia nem atualiza o 9Router Proxy. A disponibilidade dos modelos, limites,
custos e acesso à internet dependem do servidor 9Router e dos provedores que
você configurar nele.
