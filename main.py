import discord
from discord import app_commands
from discord.ui import View, Button
from discord.ext import commands
import yt_dlp
import youtube_dl


# ============================================================
#  CLIENTE DO BOT (mantive igual você fez)
# ============================================================
class BotDiscord(discord.Client):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()
        print("✔️ Comandos sincronizados com sucesso!")

    async def on_ready(self):
        print(f"🤖 O bot {self.user} foi iniciado com sucesso!")

bot = BotDiscord()

import random

@bot.tree.command(name="meme", description="Envia um meme aleatório 😂")
async def meme(interaction: discord.Interaction):

    memes = [
        {
            "texto": "Quando o código funciona de primeira 🤯",
            "imagem": "https://i.imgflip.com/30b1gx.jpg"
        },
        {
            "texto": "Eu depois de prometer que ia dormir cedo",
            "imagem": "https://i.imgflip.com/1bij.jpg"
        },
        {
            "texto": "Debugando às 3 da manhã",
            "imagem": "https://i.imgflip.com/26am.jpg"
        },
        {
            "texto": "Quando o bot finalmente liga",
            "imagem": "https://i.imgflip.com/4t0m5.jpg"
        },
        {
            "texto": "Programador médio",
            "imagem": "https://i.imgflip.com/2gnnjh.jpg"


        
        }
    ]

    meme = random.choice(memes)

    embed = discord.Embed(
        title="😂 MEME",
        description=meme["texto"],
        color=discord.Color.random()
    )
    embed.set_image(url=meme["imagem"])
    embed.set_footer(text="Sistema de memes automático")

    await interaction.response.send_message(embed=embed)

# ============================================================
#  SISTEMA DE VERIFICAÇÃO
# ============================================================

@bot.tree.command(name="verificacao", description="Cria a mensagem de verificação com reação.")
async def verificacao(interaction: discord.Interaction):

    embed = discord.Embed(
        title="🔓 LIBERAR ACESSO AO SERVIDOR",
        description=(
            "**Por motivos de segurança**, pedimos que você clique no emoji abaixo para liberar o acesso "
            "ao servidor completo.\n\n"
            "Isso nos ajuda a evitar contas mal-intencionadas e manter nossa comunidade segura! 💚"
        ),
        color=discord.Color.green()
    )

    embed.set_image(url="https://media.discordapp.net/attachments/1042006747302330440/1448064627358437386/Gemini_Generated_Image_pv7rdnpv7rdnpv7r.png?ex=693be106&is=693a8f86&hm=31395fd89393d4d50607778ae109ac89f975e5e1911daebdc17ae70fab144302&=&format=webp&quality=lossless&width=1008&height=1008")
    embed.set_footer(text="Sistema automático de verificação")

    msg = await interaction.channel.send(embed=embed)
    await msg.add_reaction("✅")

    await interaction.response.send_message("Mensagem de verificação enviada!", ephemeral=True)

    # Salva o ID da mensagem para reação
    bot.verificacao_msg_id = msg.id

@bot.event
async def on_raw_reaction_add(payload):

    # Garante que é da mensagem certa
    if payload.message_id != getattr(bot, "verificacao_msg_id", None):
        return

    if str(payload.emoji) != "✅":
        return

    guild = bot.get_guild(payload.guild_id)
    member = guild.get_member(payload.user_id)

    # Evita dar cargo ao próprio bot
    if member.bot:
        return

    # ID do cargo que libera o servidor
    CARGO_VERIFICADO = 1068213195677892713  # ← coloque o ID do cargo aqui

    cargo = guild.get_role(CARGO_VERIFICADO)
    await member.add_roles(cargo)

    try:
        await member.send("🎉 Você foi verificado com sucesso e agora tem acesso total ao servidor!")
    except:
        pass  # Caso o usuário não permita DMs


# ============================================================
#  SISTEMA DE LOGS
# ============================================================

ID_CANAL_LOGS = 1448062758158336171

async def log_message(guild, embed):
    canal_log = guild.get_channel(ID_CANAL_LOGS)
    if canal_log:
        await canal_log.send(embed=embed)


# ============================================================
#  EVENTO on_message (unificado — sem conflitos)
# ============================================================
xp_data = {}

def add_xp(user, guild):
    if guild.id not in xp_data:
        xp_data[guild.id] = {}

    if user.id not in xp_data[guild.id]:
        xp_data[guild.id][user.id] = {"xp": 0, "level": 1}

    xp_data[guild.id][user.id]["xp"] += 10
    xp = xp_data[guild.id][user.id]["xp"]
    level = xp_data[guild.id][user.id]["level"]

    if xp >= level * 100:
        xp_data[guild.id][user.id]["level"] += 1
        xp_data[guild.id][user.id]["xp"] = 0
        return True

    return False


@bot.event
async def on_message(message):
    # IGNORAR BOTS
    if message.author.bot:
        return

    # -------------------------
    # LOG: mensagem enviada
    # -------------------------
    embed = discord.Embed(
        title="💬 Mensagem enviada",
        description=f"**Autor:** {message.author.mention}\n"
                    f"**Canal:** {message.channel.mention}\n"
                    f"**Mensagem:**\n{message.content}",
        color=0x3498db
    )
    await log_message(message.guild, embed)

    # -------------------------
    # SISTEMA DE XP
    # -------------------------
    level_up = add_xp(message.author, message.guild)

    if level_up:
        level = xp_data[message.guild.id][message.author.id]["level"]
        await message.channel.send(
            f"🎉 {message.author.mention} **subiu para o level {level}!**"
        )

    # NECESSÁRIO para slash commands funcionarem
    await bot.process_commands(message)


# ============================================================
# LOGS EXTRAS (edição, exclusão, canais, cargos)
# ============================================================

@bot.event
async def on_message_delete(message):
    if message.author.bot:
        return

    embed = discord.Embed(
        title="🗑 Mensagem apagada",
        description=f"**Autor:** {message.author.mention}\n"
                    f"**Canal:** {message.channel.mention}\n"
                    f"**Conteúdo apagado:**\n{message.content}",
        color=0xe74c3c
    )
    await log_message(message.guild, embed)


@bot.event
async def on_message_edit(before, after):
    if before.author.bot:
        return
    if before.content == after.content:
        return

    embed = discord.Embed(
        title="✏️ Mensagem editada",
        description=f"**Autor:** {before.author.mention}\n"
                    f"**Canal:** {before.channel.mention}\n\n"
                    f"**Antes:**\n{before.content}\n\n"
                    f"**Depois:**\n{after.content}",
        color=0xf1c40f
    )
    await log_message(before.guild, embed)


# ============================================================
# COMANDOS DE MODERAÇÃO (funcionando agora)
# ============================================================

@bot.tree.command(name="clear", description="Apaga mensagens do chat")
@app_commands.describe(qtd="Quantidade de mensagens")
async def clear(interaction: discord.Interaction, qtd: int):
    await interaction.channel.purge(limit=qtd)
    await interaction.response.send_message(
        f"🧹 Apaguei **{qtd}** mensagens!", ephemeral=True
    )


@bot.tree.command(name="kick", description="Expulsa um usuário")
@app_commands.describe(usuario="Usuário", motivo="Motivo")
async def kick(interaction, usuario: discord.Member, motivo: str = "Nenhum"):
    await usuario.kick(reason=motivo)
    await interaction.response.send_message(
        f"👢 {usuario.mention} foi expulso! Motivo: {motivo}"
    )


@bot.tree.command(name="ban", description="Bane um usuário")
async def ban(interaction, usuario: discord.Member, motivo: str = "Nenhum"):
    await usuario.ban(reason=motivo)
    await interaction.response.send_message(
        f"🔨 {usuario.mention} foi banido! Motivo: {motivo}"
    )


@bot.tree.command(name="unban", description="Desbanir alguém")
async def unban(interaction, user: str):
    nome, tag = user.split("#")
    for ban in await interaction.guild.bans():
        if ban.user.name == nome and ban.user.discriminator == tag:
            await interaction.guild.unban(ban.user)
            await interaction.response.send_message(f"♻️ {user} desbanido!")
            return
    await interaction.response.send_message("Usuário não encontrado.", ephemeral=True)


# ============================================================
# SISTEMA DE MÚSICA (corrigido e funcionando)
# ============================================================

queue = {}  # fila por servidor

def tocar(guild_id, voice):
    if queue[guild_id]:
        url = queue[guild_id].pop(0)
        ydl_opts = {'format': 'bestaudio'}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            audio = info["url"]

        voice.play(
            discord.FFmpegPCMAudio(audio),
            after=lambda e: tocar(guild_id, voice)
        )


@bot.tree.command(name="play", description="Toca música")
async def play(interaction, url: str):
    user_channel = interaction.user.voice.channel
    voice = interaction.guild.voice_client

    if not voice:
        voice = await user_channel.connect()

    if interaction.guild.id not in queue:
        queue[interaction.guild.id] = []

    queue[interaction.guild.id].append(url)

    await interaction.response.send_message("🎶 Música adicionada à fila!")

    if not voice.is_playing():
        tocar(interaction.guild.id, voice)


@bot.tree.command(name="skip", description="Pula música")
async def skip(interaction):
    voice = interaction.guild.voice_client
    if voice:
        voice.stop()
        await interaction.response.send_message("⏭ Música pulada!")


@bot.tree.command(name="stop", description="Para tudo")
async def stop(interaction):
    voice = interaction.guild.voice_client
    queue[interaction.guild.id] = []
    if voice:
        voice.stop()
        await voice.disconnect()
    await interaction.response.send_message("⛔ Música parada!")


# ============================================================
# BOAS-VINDAS + AUTO-CARGO
# ============================================================

@bot.event
async def on_member_join(member):
    canal = member.guild.get_channel(1448012580416131103)
    if canal:
        embed = discord.Embed(
            title="👋 Bem-vindo!",
            description=f"{member.mention}, aproveite o servidor!",
            color=0x2ecc71
        )
        await canal.send(embed=embed)


@bot.event
async def on_member_remove(member):
    canal = member.guild.get_channel(1448712329452851323)
    if canal:
        await canal.send(f"📤 **{member} saiu do servidor.**")


# ============================================================
# PAINEL DE TICKET
# ============================================================

class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(Button(label="🎫 Abrir Ticket", style=discord.ButtonStyle.green, custom_id="ticket_open"))


@bot.event
async def on_interaction(interaction):
    if interaction.type.name == "component":
        if interaction.data["custom_id"] == "ticket_open":
            canal = await interaction.guild.create_text_channel(
                name=f"ticket-{interaction.user.name}",
                overwrites={
                    interaction.guild.default_role: discord.PermissionOverwrite(read_messages=False),
                    interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
                    interaction.guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True),
                }
            )
            await canal.send(f"🎫 {interaction.user.mention}, explique seu problema.")
            await interaction.response.send_message("Ticket criado!", ephemeral=True)


@bot.tree.command(name="ticket", description="Envia painel de ticket")
async def ticket(interaction):
    view = TicketView()
    embed = discord.Embed(
        title="🎟 Sistema de Tickets",
        description="Clique no botão abaixo para abrir um ticket.",
        color=0x3498db
    )
    await interaction.response.send_message(embed=embed, view=view)


# ============================================================
# COMANDOS NORMAIS
# ============================================================

@bot.tree.command(name="olamundo")
async def ola_mundo(interaction):
    await interaction.response.send_message(f"Olá {interaction.user.mention}!")


@bot.tree.command(name="soma")
async def soma(interaction, num1: int, num2: int):
    await interaction.response.send_message(f"Resultado: {num1 + num2}")


@bot.tree.command(name="ping")
async def ping(interaction):
    await interaction.response.send_message("🏓 Pong!")


@bot.tree.command(name="abraço")
async def abraco(interaction, usuario: discord.User):
    await interaction.response.send_message(f"🤗 {interaction.user.mention} abraçou {usuario.mention}!")


@bot.tree.command(name="beijar")
async def beijar(interaction, usuario: discord.User):
    await interaction.response.send_message(f"💋 {interaction.user.mention} beijou {usuario.mention}!")


@bot.tree.command(name="tapa")
async def tapa(interaction, usuario: discord.User):
    await interaction.response.send_message(f"👋 {interaction.user.mention} deu um tapa em {usuario.mention}! 😳")


# ============================================================
# EXECUTAR BOT
# ============================================================
bot.run("MTQ0ODE1MzgwNDI2MzM5NTMzOQ.G-a8f3.1X4G36RcMNGkC4lC23GzKzWo7HGJOgYEVr2h1I")
