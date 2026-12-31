# Bot de rolagem de dados para Discord

Bot simples em Python usando `discord.py`. Para rolar, basta escrever uma mensagem normal no canal do Discord — não usa `/`, lista de comandos ou prefixo `!`.

## Como usar no chat

| Mensagem | O que acontece |
|---|---|
| `d2` | Rola 1 dado de 2 lados |
| `d6` | Rola 1 dado de 6 lados |
| `d20` | Rola 1 dado de 20 lados |
| `d100` | Rola 1 dado de 100 lados |
| `d1000` | Rola 1 dado de 1000 lados |
| `2d6` | Rola 2 dados de 6 lados e soma os resultados |
| `3d8+2` | Rola 3 dados de 8 lados e soma 2 |
| `d20 -2` | Rola 1d20 e subtrai 2 |
| `d20 vantagem` | Rola 2d20 e mantém o maior |
| `d20 desvantagem +4` | Rola 2d20, mantém o menor e soma 4 |

Também aceita os atalhos `adv` e `desv`. Pode haver espaço antes do modificador: `3d8 +2`.

## Limites

- Dados permitidos: de d2 até d1000.
- Quantidade por comando: de 1 até 100 dados.
- Modificador: de -1000 até +1000.
- Vantagem e desvantagem: somente em uma rolagem de 1d20.
- O bot destaca 20 e 1 naturais quando a rolagem é de um único D20. A aplicação de efeitos de crítico depende das regras do RPG.

## 1. Preparar o projeto

Instale Python 3.10 ou superior. Abra um terminal nesta pasta e execute:

```bash
python -m venv .venv
```

No Windows:

```powershell
.venv\Scripts\activate
```

No Linux/macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

## 2. Criar o bot no Discord

1. Acesse https://discord.com/developers/applications.
2. Clique em **New Application** e dê um nome ao bot.
3. Abra a aba **Bot** e adicione/crie o usuário bot, se solicitado.
4. Copie o token do bot. Não compartilhe esse token com ninguém.
5. Na pasta do projeto, copie `.env.example` para `.env` e coloque o token em `DISCORD_TOKEN`.
6. Ainda na aba **Bot**, localize **Privileged Gateway Intents** e ative **Message Content Intent**.

> Essa permissão é necessária porque o bot identifica os dados lendo mensagens comuns. Ela precisa estar ativada no portal e no código.

## 3. Convidar o bot para o servidor

No Developer Portal, abra **Installation** ou **OAuth2 / URL Generator** e selecione o escopo `bot`.

Conceda ao bot estas permissões no servidor:

- **View Channels**;
- **Send Messages**;
- **Embed Links**.

Não é necessário selecionar `applications.commands`, pois esta versão não usa comandos de barra.

## 4. Executar

Com o ambiente virtual ativado:

```bash
python main.py
```

Deixe o programa em execução. No canal em que o bot tiver acesso, basta escrever, por exemplo, `d20`, `d1000` ou `3d8+2`.

## Segurança

- Nunca publique o arquivo `.env` nem envie seu token em mensagens.
- Se o token vazar, regenere-o na aba **Bot** do Developer Portal.
- O bot ignora mensagens enviadas por outros bots para evitar ciclos de resposta.
