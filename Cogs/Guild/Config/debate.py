"""
Copyright (C) 2022  Gouenji Shuuya <aaptaha@gmail.com>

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
from typing import Union

# Import external dependencies
import aiosqlite

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.ask import ask_channel, ask_role
from Factory.embed import create_embed
from Factory.translator import anuvaadak


SQL_CMD_SETTING_UPDATE = "UPDATE config SET value=? WHERE setting=?;"


async def enable_debate(self, ctx: Context) -> bool:
    """Enables debate functionality."""

    _ = anuvaadak(source=__file__, ctx=ctx)

    # Get the mod role, with a menu

    who_mods = _("Pick the debate moderators' role, in 20s.")
    debate_mod_role = await ask_role(
        ctx, who_mods, timeout=20,
        timeout_content=_("Slomo can't even pick a role.")
    )

    if debate_mod_role is None:
        return False

    # Get the debate channel, with a menu

    where_to = _("Pick the channel where the debates would be held. "
                 "You have 20 seconds.")
    debate_text = await ask_channel(
        ctx, where_to, timeout=20,
        timeout_content=_("Slomo can't even pick a channel.")
    )

    if debate_text is None:
        return False

    # Save the settings.

    try:
        update_cursor = await self.bot.executemany_sql(
            SQL_CMD_SETTING_UPDATE,
            params=[
                (debate_text.id, "debate_text"),
                (debate_mod_role.id, "debate_mod_role"),
            ],
            guild_id=ctx.guild.id,
            cursor=True
        )
    except aiosqlite.Error:
        fail = _("Error modifying settings... Please use `/aa refresh_db`.")
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=fail))
        return False
    else:
        if update_cursor.rowcount != 2:
            fail = _("Error modifying settings... Please use "
                     "`/aa refresh_db`.")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail,
                                              no_donate_str=True))
            return False

    await self.bot.commit_sql_transaction(ctx.guild.id)

    done = _("Done! Check my perms in {channel}:")
    done = done.format(channel=debate_text.mention) + "\n"

    done += cleandoc("""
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
    await ctx.send(embed=create_embed(ctx, description=done,
                                      title=_("Debate is now enabled!")))

    return True
# End of enable_debate()


async def disable_debate(self, ctx: Context) -> bool:
    """Disables debate functionality."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    try:
        await self.bot.executemany_sql(
            SQL_CMD_SETTING_UPDATE,
            guild_id=ctx.guild.id,
            params=[
                (0, "debate_text"),
                (0, "debate_mod_role"),
            ]
        )
    except aiosqlite.Error:
        fail = _("Error modifying settings... Please use `/aa refresh_db`.")
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=fail))
        return False
    else:
        # Save it
        await self.bot.commit_sql_transaction(ctx.guild.id)
        return True
# End of disable_debate()


async def get_debate_settings(
    self,
    ctx: Context
) -> Union[tuple[discord.TextChannel, discord.Role], bool]:
    """Get the debate config if it exists / set up, otherwise returns False."""

    try:
        cursor = await self.bot.execute_sql(
            "SELECT setting, value FROM config WHERE setting IN "
            "('debate_text', 'debate_mod_role');",
            params=None, guild_id=ctx.guild.id, cursor=True
        )
    except aiosqlite.Error:
        return False

    # cursor.fetchall() returns list of tuple, here like:
    # [(debate_text, 92385432743489), (debate_mod_role, 2794273942394624)]
    values = await cursor.fetchall()

    if len(values) != 2 or values[0][1] == values[1][1] == 0:
        return False

    values = dict(values)
    debate_text = ctx.guild.get_channel(values["debate_text"])
    debate_mod_role = ctx.guild.get_role(values["debate_mod_role"])

    if (
        debate_mod_role is None
        or not isinstance(debate_text, discord.TextChannel)
    ):
        return False

    return (debate_text, debate_mod_role)
# End of get_debate_settings()


# End of file
