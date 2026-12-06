"""
Copyright (C) 2020  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import external dependencies
import aiosqlite

# Import discord.py stuff
import discord
from discord.ext import commands


# Command decorators
@commands.command(description="Add money to someone's account")
# Command definition starts
async def paisa_do(
    self, ctx: commands.Context,
    member: discord.Member,
    paise: int
) -> None:

    try:
        # Open the account if missing (like if they joined while I was off)
        await self.bot.open_bank_accounts(ctx.guild.id, member.id)

        cursor = await self.bot.execute_sql(
            "UPDATE bank SET paise=paise+? WHERE user=?;",
            params=(paise, member.id), guild_id=ctx.guild.id, cursor=True
        )
    except aiosqlite.OperationalError:
        await ctx.send("Problem with database.")
    else:
        if cursor.rowcount != 1:
            await ctx.send("Add was unsuccessful!")
        else:
            await self.bot.commit_sql_transaction(ctx.guild.id)
            await ctx.send(f"Gave ₹{paise / 100} to {member.mention}!")

        # Here, as there's no cursor if the above failed
        await cursor.close()
# End of paisa_do()


# End of file
