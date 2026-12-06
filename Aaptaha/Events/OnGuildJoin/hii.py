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
import asyncio
from inspect import cleandoc

# Import discord.py stuff
import discord
from discord.ext.commands import Bot

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed

# Import function to check which channel has perms so as to send messages
from .get_channel import get_channel_with_perms


async def namaskaaram(
    self: Bot, guild: discord.Guild,
    *,
    try_again: int = 0
) -> None:
    """Send namaste / hii when bot joins the server"""

    hello_message = cleandoc(f"""
        Hey! 👋👋

        Aaptaha is glad to be in {guild.name}!

        Go to the bot channel and try `/help`, or `/सहायता` in Hindi!
    """)

    db_message = ("Database for this server has been created (if not already "
                  "existing).\nUse the `about` command to know more.")

    # Send the message

    while channel := next(get_channel_with_perms(guild)):  # None => False
        permissions = channel.permissions_for(guild.me)

        if permissions.send_messages:  # Perms can change the next instant!
            if not permissions.embed_links:
                # Send normal message if embed perms not there
                await channel.send(hello_message + "\n\n" + db_message)
            else:
                await channel.send(
                    embed=create_embed(
                        None,
                        title="**Namaste / नमस्ते !**",
                        description=hello_message,
                        thumbnail=asset_url(
                            source=__file__,
                            path="Assets/on_guild_join_msg.gif"
                        ),
                    )
                )

                await channel.send(
                    embed=create_embed(
                        title="**Note**", description=db_message,
                        footer="Aaptaha respects a server's privacy."
                    )
                )

            break
    else:
        # Couldn't send a message. It could be that the server mod needs to add
        # perms, so just wait for it. We will try thrice, waiting less for the
        # first try as most of the times perms are given quickly.
        if 0 <= try_again <= 3:
            await asyncio.sleep(60 if try_again != 0 else 30)
            await namaskaaram(self, guild, try_again=(try_again + 1))

# End of namaskaaram()


# End of file
