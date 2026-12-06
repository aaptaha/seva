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
    name="blacklist",
    description=("You need `manage server` and `manage messages` permissions."
                 "\nSome channels must be whitelisted before doing this. This "
                 "command removes channels from whitelist."
                 "\n\nUsage:\n`/aa blacklist #channel1 #channel2 ...`\n\n"
                 "You cannot blacklist all channels. If you do so, I will "
                 "whitelist all channels because you are too stupid."),
    brief="Remove channels from whitelist.",
    aliases=["अनुमति_लो", "અનુમતિ_લો", "ಅನುಮತಿ_ತೆಗೆ"]
)
@commands.guild_only()
@commands.has_permissions(manage_guild=True, manage_messages=True)
# Command definition starts
async def anumati_lo(
    self,
    ctx: commands.Context,
    channels: commands.Greedy[discord.TextChannel] = None
) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    path = f"./Dattaamshanidhi/{ctx.guild.id}/Whitelist"

    if not await asyncos.path.isdir(path):
        fail = _("No whitelisted channels to blacklist.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if channels is None:
        channels = [ctx.channel]

    # Remove files

    channels_failed = []
    failed = ""

    for channel in channels:
        try:
            file_path = f"{path}/{channel.id}"
            await asyncos.remove(file_path)

        except FileNotFoundError:
            already = _("{channel} was already blacklisted.")
            failed += already.format(channel=channel.mention) + "\n"
            channels_failed.append(channel)

        except IsADirectoryError:
            await aio_rmtree(path)
            already = _("{channel} was probably already blacklisted.")
            failed += already.format(channel=channel.mention) + "\n"
            channels_failed.append(channel)

    if channels_failed:  # Not an empty string
        await ctx.send(embed=create_embed(ctx, error=True, description=failed))
        if channels_failed == channels:  # Exceptions for all channels
            return

    # Send confirmation

    title = _("Blacklist successful!")

    okay = _("Blacklisted {channels}. Commands won't run in them.")
    okay = okay.format(channels=", ".join(channel.mention
                                          for channel in channels))

    await ctx.send(embed=create_embed(ctx, title=title, description=okay))
# End of anumati_lo()


# End of file
