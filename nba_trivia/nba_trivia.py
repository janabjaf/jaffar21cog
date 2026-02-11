import discord
import random
import asyncio
from redbot.core import commands
from nba_api.stats.static import teams, players
from unidecode import unidecode

class NBATrivia(commands.Cog):
    """NBA Trivia Game: Guess Teams and Players!"""

    def __init__(self, bot):
        self.bot = bot
        self._teams = teams.get_teams()
        self._players = [p for p in players.get_players() if p['is_active']] 
        # For a bigger list, we could include inactive, but 'famous' is hard to filter.
        # We start with active players (~530).

    def normalize(self, text):
        """Normalize text for comparison (lowercase, remove accents, strip)."""
        return unidecode(text).lower().strip()

    def check_answer(self, message, answers):
        """Check if message content matches any of the valid answers."""
        content = self.normalize(message.content)
        for ans in answers:
            if self.normalize(ans) == content:
                return True
        return False

    @commands.command()
    async def teamtrivia(self, ctx):
        """Guess the NBA Team from its logo!"""
        if not self._teams:
            await ctx.send("Could not load NBA teams data.")
            return

        team = random.choice(self._teams)
        team_id = team['id']
        full_name = team['full_name']
        nickname = team['nickname']
        city = team['city']
        
        # Valid answers: Full Name ("Los Angeles Lakers"), Nickname ("Lakers"), City + Nickname
        valid_answers = [full_name, nickname, f"{city} {nickname}"]
        
        # Construct Logo URL
        # Pattern: https://cdn.nba.com/logos/nba/{id}/primary/L/logo.svg
        # Note: Discord might not preview SVG well on all clients, but it's the standard source.
        # Alternative PNG source: https://a.espncdn.com/i/teamlogos/nba/500/{abbrev}.png
        # We will use the ESPN one as it's often more reliable for PNG rendering in Embeds.
        abbreviation = team['abbreviation'].lower()
        image_url = f"https://a.espncdn.com/i/teamlogos/nba/500/{abbreviation}.png"

        embed = discord.Embed(title="Who is this NBA Team?", color=discord.Color.blue())
        embed.set_image(url=image_url)
        embed.set_footer(text="You have 15 seconds to answer!")

        await ctx.send(embed=embed)

        def check(m):
            return m.channel == ctx.channel and not m.author.bot and self.check_answer(m, valid_answers)

        try:
            msg = await self.bot.wait_for("message", check=check, timeout=15.0)
            await ctx.send(f"Correct! {msg.author.mention} guessed **{full_name}**!")
        except asyncio.TimeoutError:
            await ctx.send(f"Time's up! The correct answer was **{full_name}**.")

    @commands.command()
    async def playertrivia(self, ctx):
        """Guess the NBA Player from their headshot!"""
        if not self._players:
            await ctx.send("Could not load NBA players data.")
            return

        player = random.choice(self._players)
        player_id = player['id']
        full_name = player['full_name']
        first_name = player['first_name']
        last_name = player['last_name']
        
        # Valid answers: Full Name, Last Name
        valid_answers = [full_name, last_name]
        
        # Headshot URL
        # Pattern: https://ak-static.cms.nba.com/wp-content/uploads/headshots/nba/latest/260x190/{id}.png
        image_url = f"https://ak-static.cms.nba.com/wp-content/uploads/headshots/nba/latest/260x190/{player_id}.png"

        embed = discord.Embed(title="Who is this NBA Player?", color=discord.Color.red())
        embed.set_image(url=image_url)
        embed.set_footer(text="You have 15 seconds to answer!")

        await ctx.send(embed=embed)

        def check(m):
            return m.channel == ctx.channel and not m.author.bot and self.check_answer(m, valid_answers)

        try:
            msg = await self.bot.wait_for("message", check=check, timeout=15.0)
            await ctx.send(f"Correct! {msg.author.mention} guessed **{full_name}**!")
        except asyncio.TimeoutError:
            await ctx.send(f"Time's up! The correct answer was **{full_name}**.")
