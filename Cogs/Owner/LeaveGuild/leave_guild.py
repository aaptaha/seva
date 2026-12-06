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

# Import standard library dependencies
import asyncio
import sys
from typing import Optional

# Import discord.py stuff
import discord
from discord.ext import commands

# Import function to check which channel has perms so as to send messages
from Aaptaha.Events.OnGuildJoin.get_channel import get_channel_with_perms


# Command decorators
@commands.command(description="Leave a server (id or context)")
# Command definition starts
async def gaddi_lele(
    self, ctx: commands.Context,
    server_id: Optional[int]
) -> None:

    if server_id is None:
        guild = ctx.guild
    else:
        guild = discord.utils.get(self.bot.guilds, id=server_id)
        if guild is None:
            await ctx.send("Bhootbanglaa na dhundhvao.")
            return

    await ctx.send(f"Are you sure you want to leave `{guild.name}`?")

    def check(m):
        return m.author == ctx.author and m.content.lower() == "yes"

    try:
        await self.bot.wait_for("message", timeout=10, check=check)
    except asyncio.TimeoutError:
        await ctx.send("No response, huh...")
        return
    else:
        # It's a generator, which gives None if there's no channel
        channel = next(get_channel_with_perms(guild))
        try:
            await channel.send("https://www.youtube.com/watch?v=IJNR_UVLDhs")
        except Exception as e:
            print(e, file=sys.stderr)
        finally:
            await guild.leave()
# End of gaddi_lele()


# End of file
