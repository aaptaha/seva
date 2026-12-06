"""
Copyright (C) 2021  Gouenji Shuuya <aaptaha@gmail.com>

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
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import global helper functions
from Sahaayaka.remove_folder import aio_rmtree


# Command decorators
@commands.command(
    name="whitelist",
    description=("You need `manage server` and `manage messages` permissions."
                 "\n\nUsage:\n`/aa whitelist #channel1 #channel2 ...`\n\n"
                 "To allow in all channels, just use `/aa whitelist` to "
                 "remove any blacklisting."),
    brief="Whitelist channels to curb bot spam in other channels.",
    aliases=[
        "अनुमति", "अनुमति_दो", "અનુમતિ", "અનુમતિ_આપો",
        "ಅನುಮತಿ", "ಅನುಮತಿ_ಕೊಡು"
    ]
)
@commands.guild_only()
@commands.has_permissions(manage_guild=True, manage_messages=True)
# Command definition starts
async def anumati_do(
    self,
    ctx: commands.Context,
    channels: commands.Greedy[discord.TextChannel] = None
) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    path = f"./Dattaamshanidhi/{ctx.guild.id}/Whitelist"

    if channels is None:
        if await asyncos.path.isdir(path):
            await aio_rmtree(path)
            success = _("Removed blacklisting, commands can run anywhere.")
            await ctx.send(embed=create_embed(ctx, title=_("Free speech!"),
                                              description=success))
        else:
            fail = _("Whitelist which channels?")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
        # We return either way
        return

    # Make folder if not exists
    await asyncos.makedirs(path, exist_ok=True)

    # Create empty files denoting whitelisted channels
    for channel in channels:
        open(f"{path}/{channel.id}", "w+").close()  # Fast operation

    # Send confirmation

    title = _("Whitelist successful!")

    okay = _("Whitelisted {channels}. Commands won't run outside them.")
    okay = okay.format(channels=", ".join(channel.mention
                                          for channel in channels))

    await ctx.send(embed=create_embed(ctx, title=title, description=okay))
# End of anumati_do()


# End of file
