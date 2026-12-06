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

# Import standard library dependencies
from inspect import cleandoc
from typing import Optional

# Import external dependencies
import aiosqlite

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import discord.py stuff
import discord
from discord.ext.commands import Bot, Context


async def get_debate_arena(
    bot: Bot,
    ctx: Context
) -> Optional[tuple[discord.TextChannel, discord.Role]]:
    """Get the requisite channel and mod's role to manage debate."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    error_msg = _("Error getting debate config. Use `/aa refresh_db`.")

    try:
        cursor = await bot.execute_sql(
            "SELECT setting, value FROM config WHERE setting IN "
            "('debate_text', 'debate_mod_role');",
            params=None, guild_id=ctx.guild.id, cursor=True
        )
    except aiosqlite.Error:
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=error_msg))
        return

    # cursor.fetchall() returns list of tuple, here like:
    # [(debate_text, 92385432743489), (debate_mod_role, 2794273942394624)]
    values = await cursor.fetchall()

    # If key doesn't exist, tuple won't exist. We had queried for 2 keys.
    if len(values) != 2:
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=error_msg))
        return

    # If a value is not set, it will return 0 as it is default value.
    if values[0][1] == 0 or values[1][1] == 0:
        error_msg = _("Set up debate with `/aa config` first!")
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=error_msg))
        return

    # Get the configuration
    values = dict(values)
    debate_text = ctx.guild.get_channel(values["debate_text"])
    debate_mod_role = ctx.guild.get_role(values["debate_mod_role"])

    # Check for valid role
    if debate_mod_role is None:
        error_msg = _("Cannot find debate moderator role with ID `{id}`. "
                      "Please reconfigure.")
        error_msg = error_msg.format(id=values["debate_mod_role"])
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=error_msg))
        return

    # Check for valid channel
    if not isinstance(debate_text, discord.TextChannel):
        error_msg = _("Cannot find debate text channel with ID `{id}`. "
                      "Please reconfigure.")
        error_msg = error_msg.format(id=values["debate_text"])
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=error_msg))
        return

    # Check for perms in the debate channel

    perms = debate_text.permissions_for(ctx.guild.me)
    if not (
        perms.read_messages
        and perms.read_message_history
        and perms.send_messages
        and perms.embed_links
        and perms.attach_files

        and perms.manage_channels
        and perms.manage_permissions

        and perms.create_public_threads
        and perms.send_messages_in_threads
        and perms.manage_threads
    ):
        error_msg = _("Fix my perms in {channel}:")
        error_msg = error_msg.format(channel=debate_text.mention) + "\n"
        error_msg += cleandoc("""
            ```
            - Read messages
            - Read message history
            - Send messages
            - Embed links
            - Attach files

            - Manage channel
            - Manage permissions

            - Create public threads
            - Send messages in threads
            - Manage threads
            ```
        """)
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=error_msg))
        return

    # All okay, return the requisite values!
    return debate_text, debate_mod_role
# End of get_debate_arena()


# End of file
