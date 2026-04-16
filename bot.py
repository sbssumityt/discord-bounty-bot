import discord
from discord.ext import commands
import json
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "data.json"

# -----------------------
# DATA HANDLING
# -----------------------

def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# -----------------------
# BOT READY
# -----------------------

@bot.event
async def on_ready():
    print(f"🔥 Logged in as {bot.user}")

# -----------------------
# UPDATE COMMAND
# -----------------------

@bot.command()
async def update(ctx, member: discord.Member, bounty: float):
    data = load_data()
    user_id = str(member.id)

    if user_id not in data:
        data[user_id] = {
            "name": member.name,
            "bounty": bounty,
            "last": bounty,
            "no_progress": 0
        }
        msg = f"✅ {member.name} added with {bounty}M bounty"
    else:
        prev = data[user_id]["bounty"]
        gain = min(bounty - prev, 30 - prev)  # cap at 30M

        data[user_id]["last"] = prev
        data[user_id]["bounty"] = bounty

        if gain > 0:
            data[user_id]["no_progress"] = 0
        else:
            data[user_id]["no_progress"] += 1

        msg = f"📈 {member.name} updated: {prev}M → {bounty}M"

    save_data(data)
    await ctx.send(msg)

# -----------------------
# WEEKLY REPORT
# -----------------------

@bot.command()
async def report(ctx):
    data = load_data()

    top = []
    warnings = []

    for user in data.values():
        gain = user["bounty"] - user["last"]

        if gain >= 0.5:
            top.append((user["name"], gain))

        if user["no_progress"] >= 2:
            warnings.append(user["name"])

    msg = "🔥 **Weekly Bounty Report** 🔥\n\n"

    if top:
        msg += "🏆 **Top Hunters (+0.5M or more):**\n"
        for name, gain in top:
            msg += f"- {name}: +{gain:.2f}M\n"

    if warnings:
        msg += "\n⚠️ **No Progress (2+ weeks):**\n"
        for name in warnings:
            msg += f"- {name}\n"

    if not top and not warnings:
        msg += "No major changes this week."

    await ctx.send(msg)

# -----------------------
# LEADERBOARD
# -----------------------

@bot.command()
async def leaderboard(ctx):
    data = load_data()

    sorted_users = sorted(data.values(), key=lambda x: x["bounty"], reverse=True)

    msg = "👑 **Crew Leaderboard** 👑\n\n"

    for i, user in enumerate(sorted_users[:10], start=1):
        msg += f"{i}. {user['name']} — {user['bounty']}M\n"

    await ctx.send(msg)

# -----------------------
# RESET WEEK (OPTIONAL)
# -----------------------

@bot.command()
async def resetweek(ctx):
    data = load_data()

    for user in data.values():
        user["last"] = user["bounty"]

    save_data(data)
    await ctx.send("🔄 Weekly baseline reset complete.")

# -----------------------
# RUN BOT (ENV VARIABLE)
# -----------------------

TOKEN = os.getenv("TOKEN")

if not TOKEN:
    raise ValueError("❌ TOKEN not found in environment variables")

bot.run(TOKEN)