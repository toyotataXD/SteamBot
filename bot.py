import sqlite3
import discord
from discord.ext import commands
from config import TOKEN

db_path = "games.db"
TABLO = "kayitlar"

SUTUNLAR = [
    "AppID", "Name", "Release date", "Estimated owners", "Peak CCU", "Required age",
    "Price", "DiscountDLC count", "About the game", "Supported languages",
    "Full audio languages", "Reviews", "Header image", "Website", "Support url",
    "Support email", "Windows", "Mac", "Linux", "Metacritic score", "Metacritic url",
    "User score", "Positive", "Negative", "Score rank", "Achievements",
    "Recommendations", "Notes", "Average playtime forever", "Average playtime two weeks",
    "Median playtime forever", "Median playtime two weeks", "Developers", "Publishers",
    "Categories", "Genres", "Tags", "Screenshots", "Movies"
]

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name} (ID: {bot.user.id})")


def sutun(ad):
    k = "".join(c for c in ad.lower() if c.isalnum())
    return next((s for s in SUTUNLAR if "".join(c for c in s.lower() if c.isalnum()) == k), None)


@bot.command(name="help")
async def help(ctx):
    help_message = (
        "Available commands:\n"
        "!help - Show this help message\n"
        "!search <query> - Search for a game by name\n"
        "!get <AppID> - Get detailed information about a game by its AppID\n"
        "!list <column> <value> - List games where the specified column matches the value\n"
    )
    await ctx.send(help_message)


@bot.command(name="search")
async def search(ctx, *, query: str):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f'SELECT AppID, Name FROM "{TABLO}" WHERE Name LIKE ?', ("%" + query + "%",))
    results = cursor.fetchall()
    conn.close()

    if results:
        response = "Search results:\n"
        for app_id, name in results:
            response += f"AppID: {app_id}, Name: {name}\n"
    else:
        response = "No games found matching your query."

    await ctx.send(response[:1950])


@bot.command(name="get")
async def get(ctx, app_id: int):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f'SELECT * FROM "{TABLO}" WHERE AppID = ?', (app_id,))
    result = cursor.fetchone()
    conn.close()

    if result:
        response = "Game details:\n"
        for i, value in enumerate(result):
            response += f"{SUTUNLAR[i]}: {value}\n"
    else:
        response = "No game found with the specified AppID."

    await ctx.send(response[:1950])


@bot.command(name="list")
async def list_games(ctx, column: str, *, value: str):
    column_name = sutun(column)
    if not column_name:
        await ctx.send(f"Invalid column name: {column}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    query = f'SELECT AppID, Name FROM "{TABLO}" WHERE "{column_name}" LIKE ?'
    cursor.execute(query, ("%" + value + "%",))
    results = cursor.fetchall()
    conn.close()

    if results:
        response = "Games matching your criteria:\n"
        for app_id, name in results:
            response += f"AppID: {app_id}, Name: {name}\n"
    else:
        response = "No games found matching your criteria."

    await ctx.send(response[:1950])


bot.run(TOKEN)