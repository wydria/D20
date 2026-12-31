"""Bot de RPG para rolagens de dados por mensagens comuns no Discord.

Exemplos no chat:
    d2
    d6
    d20 +3
    d1000
    2d6
    3d8+2
    2d8 - 1
    d20 vantagem
    d20 desvantagem -2
"""

import os
import re
import secrets

import discord
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError(
        "Token não encontrado. Crie um arquivo .env com DISCORD_TOKEN=seu_token."
    )

# A leitura do texto das mensagens precisa estar habilitada também no Developer Portal.
intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)

# Aceita formatos como d20, 3d6, d1000+5, 2d8 - 1 e d20 vantagem.
PADRAO_COMANDO = re.compile(
    r"^(?P<quantidade>\d{0,3})d(?P<lados>\d{1,4})(?=$|\s|[+-])(?P<argumentos>.*)$",
    re.IGNORECASE,
)
PADRAO_INICIO = re.compile(r"^\d{0,3}d\d+(?=$|\s|[+-])", re.IGNORECASE)

MODOS = {
    "vantagem": "Vantagem",
    "adv": "Vantagem",
    "desvantagem": "Desvantagem",
    "desv": "Desvantagem",
}

# Limites para evitar rolagens excessivamente grandes ou comandos abusivos.
MIN_LADOS = 2
MAX_LADOS = 1000
MAX_DADOS = 100
MAX_MODIFICADOR = 1000


def rolar_dado(lados: int) -> int:
    """Retorna um número inteiro aleatório entre 1 e a quantidade de lados."""
    return secrets.randbelow(lados) + 1


def normalizar_texto_rolagem(texto: str) -> str:
    """Junta sinal e número separados por espaço (ex.: '2d8 - 1' -> '2d8 -1')."""
    return re.sub(r"([+-])\s+(\d+)", r"\1\2", texto.strip())


def interpretar_comando(texto: str) -> tuple[int, int, int, str] | None:
    """Retorna (quantidade, lados, modificador, modo), ou None se for inválido."""
    texto_limpo = normalizar_texto_rolagem(texto)
    correspondencia = PADRAO_COMANDO.fullmatch(texto_limpo)
    if not correspondencia:
        return None

    quantidade = int(correspondencia.group("quantidade") or 1)
    lados = int(correspondencia.group("lados"))
    argumentos = (correspondencia.group("argumentos") or "").split()

    if not MIN_LADOS <= lados <= MAX_LADOS:
        return None
    if not 1 <= quantidade <= MAX_DADOS:
        return None

    modo = "Normal"
    modificador = 0
    modo_informado = False
    modificador_informado = False

    for argumento in argumentos:
        argumento = argumento.lower()

        if argumento in MODOS and not modo_informado:
            modo = MODOS[argumento]
            modo_informado = True
            continue

        if re.fullmatch(r"[+-]\d+", argumento) and not modificador_informado:
            modificador = int(argumento)
            modificador_informado = True
            if not -MAX_MODIFICADOR <= modificador <= MAX_MODIFICADOR:
                return None
            continue

        return None

    # Vantagem e desvantagem são regras de comparação entre dois D20.
    if modo != "Normal" and (lados != 20 or quantidade != 1):
        return None

    return quantidade, lados, modificador, modo


def formatar_critico(lados: int, resultado_natural: int | None) -> str:
    if lados != 20 or resultado_natural is None:
        return ""
    if resultado_natural == 20:
        return " — **20 natural! Sucesso crítico!**"
    if resultado_natural == 1:
        return " — **1 natural! Falha crítica!**"
    return ""


async def enviar_ajuda(message: discord.Message) -> None:
    await message.reply(
        "",
        mention_author=False,
    )


@bot.event
async def on_ready() -> None:
    print(f"Bot conectado como {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_message(message: discord.Message) -> None:
    if message.author.bot:
        return

    texto = message.content.strip()

    if not PADRAO_INICIO.match(texto):
        return

    comando = interpretar_comando(texto)
    if comando is None:
        try:
            await enviar_ajuda(message)
        except discord.HTTPException:
            pass
        return

    quantidade, lados, modificador, modo = comando

    modificador_visual = (
    f" {modificador:+d}".replace("+", "+ ").replace("-", "- ")
    if modificador
    else ""
)

    if modo == "Normal":
        rolagens = [rolar_dado(lados) for _ in range(quantidade)]
        total = sum(rolagens) + modificador
        nome_rolagem = f"{quantidade}d{lados}"

        if quantidade == 1:
            critico = formatar_critico(lados, rolagens[0])
            if modificador:
                resposta = f"`{total}` ← [{rolagens[0]}] {nome_rolagem}{modificador_visual}{critico}"
            else:
                resposta = f"`{total}`{critico}"
        else:
            dados_ordenados = sorted(rolagens, reverse=True)
            dados_formatados = ", ".join(str(valor) for valor in dados_ordenados)
            resposta = f"`{total}` ← [{dados_formatados}] {nome_rolagem}{modificador_visual}"
    else:
        rolagens = [rolar_dado(20), rolar_dado(20)]
        if modo == "Vantagem":
            resultado_natural = max(rolagens)
            escolha = "maior"
        else:
            resultado_natural = min(rolagens)
            escolha = "menor"

        total = resultado_natural + modificador
        dados_formatados = ", ".join(str(valor) for valor in rolagens)
        critico = formatar_critico(20, resultado_natural)
        resposta = (
            f"`{total}` ← [{dados_formatados}] 1d20 {modo.lower()} "
            f"({escolha}: {resultado_natural}){modificador_visual}{critico}"
        )

        rolagens = [rolar_dado(20), rolar_dado(20)]
        if modo == "Vantagem":
            resultado_natural = max(rolagens)
            escolha = "maior"
        else:
            resultado_natural = min(rolagens)
            escolha = "menor"

        total = resultado_natural + modificador
        dados_formatados = " ".join(f"[{valor}]" for valor in rolagens)
        critico = formatar_critico(20, resultado_natural)
        resposta = (
            f"1d20 {modo.lower()} = {dados_formatados} "
            f"({escolha}: {resultado_natural}){modificador_texto} = **{total}**{critico}"
        )

    if len(resposta) > 1950:
        resposta = resposta[:1940] + "... *(truncado)*"

    try:
        await message.reply(content=resposta, mention_author=False)
    except discord.HTTPException:
        pass


bot.run(TOKEN)
