"""
Copyright (C) 2019  Gouenji Shuuya <aaptaha@gmail.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published
by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.
"""

###############################################################################

# Import standard library dependencies
from inspect import cleandoc

# Import external dependencies
import aiosqlite
from tabulate import tabulate

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Define strings to use later
DESCRIPTION_LB = cleandoc("""
    This command shows the currency leaderboard for the server.

    Usage: `/aa lb`

    Cooldown: 10 seconds
""")


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.member)
@commands.command(
    name="leaderboard",
    description=DESCRIPTION_LB,
    brief="Shows the leaderboard",
    aliases=["lb", "क्रमसूची", "श्रेणी", "श्र", "ક્રમસૂચિ", "ಕ್ರಮಸೂಚಿ"]
)
@commands.guild_only()
# Command definition starts
async def shreni(self, ctx: commands.Context) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    # Query the database and store the result. Returns a list of tuples.
    try:
        cursor = await self.bot.execute_sql(
            "SELECT paise, user FROM bank ORDER BY paise DESC LIMIT 10;",
            params=None, guild_id=ctx.guild.id, cursor=True
        )
    except aiosqlite.Error:
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=self.db_error(ctx)))
        return
    else:
        result = await cursor.fetchall()    # List of tuples; empty if no row
        await cursor.close()

    if not result:    # If empty
        fail = (_("Weird.... leaderboard empty. :(") + "\n"
                + _("Try daily etc."))
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Since query returned immutable tuple, convert to list for mutating it
    result = [list(row) for row in result]    # List of lists

    for row in result:
        row[0] /= 100  # Change paise to rupee (int to float for viewing)

        # SQL returns user ID. Change it to nickname or username/ID if left
        user_id = row[1]
        member = ctx.guild.get_member(user_id)  # Try getting member from guild

        if member is None:
            user = self.bot.get_user(user_id)
            # TRANSLATORS: User has left the guild, so we prefix this to name
            name = _("[Left]") + " "
            name += str(user_id) if user is None else user.name
        else:
            name = member.display_name

        if len(name) > 25:  # 25 because "[Left] {user.id}" is of 25 chars
            name = name[:25] + "..."

        row[1] = name  # Replace the ID with the name

    # Tabulate the data
    table = tabulate(result, headers=["₹", _("Display name")], floatfmt=".2f")

    # TRANSLATORS: guild is name of server. Eg.-> Leaderboard for PokeMania
    title = _("**Leaderboard for {guild}**").format(guild=ctx.guild.name)
    lb_embed = create_embed(ctx, title=title, description=f"```\n{table}\n```",
                            thumbnail=asset_url(source=__file__,
                                                path="Assets/coin_tower.png"))
    # Enclosed within ``` for formatting as codeblock to render properly

    await ctx.send(embed=lb_embed)
# End of shreni()


# End of file
