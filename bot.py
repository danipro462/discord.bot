import discord
from discord.ext import commands
from discord.ui import View, Select, Button
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO

TOKEN = "token"

intents = discord.Intents.all()

bot = commands.Bot(command_prefix="!", intents=intents)

WELCOME_CHANNEL_ID = "bienvenida"
TICKET_CATEGORY_ID = 1483034040595517562
LOG_CHANNEL_ID = "log-mods"


# -----------------------------
# BOT LISTO
# -----------------------------

@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")


# -----------------------------
# BIENVENIDA CON IMAGEN
# -----------------------------

@bot.event
async def on_member_join(member):

    channel = discord.utils.get(member.guild.text_channels, name=WELCOME_CHANNEL)

    if not channel:
        return

    avatar = member.avatar.url
    response = requests.get(avatar)

    avatar_image = Image.open(BytesIO(response.content)).resize((200,200))

    background = Image.new("RGB", (900,400), (30,30,30))

    draw = ImageDraw.Draw(background)

    font = ImageFont.load_default()

    text = f"Bienvenido {member.name}\nGracias por unirte a nuestro servidor"

    draw.text((350,150), text, font=font, fill=(255,255,255))

    background.paste(avatar_image, (100,100))

    background.save("welcome.png")

    file = discord.File("welcome.png")

    await channel.send(file=file)


# -----------------------------
# SISTEMA DE TICKETS
# -----------------------------

class TicketMenu(Select):

    def __init__(self):

        options = [

            discord.SelectOption(label="Report Bug", description="Reporta un bug del juego"),
            discord.SelectOption(label="Soporte", description="Habla con soporte"),
            discord.SelectOption(label="Reportar jugador", description="Reporta a un usuario"),
            discord.SelectOption(label="Apply Staff", description="Postúlate para staff"),

        ]

        super().__init__(placeholder="Haz una selección", options=options)

    async def callback(self, interaction: discord.Interaction):

        category = discord.utils.get(interaction.guild.categories, name=TICKET_CATEGORY)

        ticket_channel = await interaction.guild.create_text_channel(

            name=f"ticket-{interaction.user.name}",
            category=category

        )

        await ticket_channel.set_permissions(interaction.guild.default_role, read_messages=False)

        await ticket_channel.set_permissions(interaction.user, read_messages=True)

        embed = discord.Embed(
            title="Ticket creado",
            description="Un moderador te ayudará pronto.",
            color=0x00ff00
        )

        await ticket_channel.send(interaction.user.mention, embed=embed)

        await interaction.response.send_message(
            f"Tu ticket fue creado: {ticket_channel.mention}",
            ephemeral=True
        )


class TicketView(View):

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketMenu())


@bot.command()
async def panel(ctx):

    embed = discord.Embed(
        title="SOPORTE GENERAL",
        description="""
Selecciona una opción:

🐞 Report Bug
🆘 Soporte
🚨 Report Player
📋 Apply Staff
""",
        color=0x5865F2
    )

    await ctx.send(embed=embed, view=TicketView())


# -----------------------------
# CERRAR TICKET
# -----------------------------

class CloseTicket(Button):

    def __init__(self):
        super().__init__(label="Cerrar Ticket", style=discord.ButtonStyle.red)

    async def callback(self, interaction: discord.Interaction):

        await interaction.channel.delete()


class CloseView(View):

    def __init__(self):
        super().__init__()
        self.add_item(CloseTicket())


@bot.command()
async def cerrar(ctx):

    await ctx.send("Pulsa para cerrar el ticket", view=CloseView())


# -----------------------------
# LOG DE BANEOS
# -----------------------------

@bot.event
async def on_member_ban(guild, user):

    log_channel = discord.utils.get(guild.text_channels, name=LOG_CHANNEL)

    embed = discord.Embed(
        title="Usuario Baneado",
        description=f"{user} fue baneado.",
        color=0xff0000
    )

    await log_channel.send(embed=embed)


# -----------------------------
# BASE ROBLOX
# -----------------------------

@bot.command()
async def roblox(ctx, username):

    url = f"https://api.roblox.com/users/get-by-username?username={username}"

    r = requests.get(url).json()

    if "Id" not in r:
        await ctx.send("Usuario no encontrado")
        return

    user_id = r["Id"]

    embed = discord.Embed(
        title=f"Perfil Roblox de {username}",
        description=f"ID: {user_id}",
        color=0x00ff00
    )

    await ctx.send(embed=embed)
    import os

bot.run(os.getenv("TOKEN"))