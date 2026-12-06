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

# Import external dependencies
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak
from Factory.ui import create_button, create_view

# Import helper functions
from Cogs.Moderation.Mute.get_config import get_mute_role  # Absolute path

# Import all config command setting functions
from .set_mute_role import set_mute_role
from .boards import (
    ANYBOARD, DELETBOARD, disable_board, enable_board, get_board_config
)
from .debate import enable_debate, disable_debate, get_debate_settings


# Command decorators
@commands.command(
    name="config",
    description=("Configure settings like mute role, deletboard, anyboard, "
                 "and debate."),
    brief="Configure some settings for the server",
    aliases=["विन्यास", "વિન્યાસ", "ವಿನ್ಯಾಸ"]
)
@commands.has_permissions(manage_guild=True)
@commands.guild_only()
# Command definition starts
async def vinyaasa(
    self,
    ctx: commands.Context
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    embed = create_embed(ctx, title=_("Server configuration!"))

    # Check if DB exists, because we store data there
    if not await asyncos.path.isdir(f"./Dattaamshanidhi/{ctx.guild.id}"):
        embed.description = _("DB doesn't exist. Recreate it.")
        await ctx.send(embed=embed)
        return

    items = []  # Will store buttons in this

    ###########################################################################

    # Show mute role, if it exists

    if isinstance(m := await get_mute_role(self.bot, ctx.guild), discord.Role):
        mute_role = m.mention
        items.append(create_button(label=_("Change mute role"),
                                   style=discord.ButtonStyle.primary))
    else:
        mute_role = _("Not set.")
        items.append(create_button(label=_("Set mute role"),
                                   style=discord.ButtonStyle.success))

    embed.add_field(name=_("Mute role"), value=mute_role, inline=False)

    ###########################################################################

    # Show deletboard and anyboard config

    # Names of the boards, and labels to set up and disable them
    boards = (
        (DELETBOARD, _("Deletboard"), _("Set up deletboard"),
         _("Disable deletboard")),
        (ANYBOARD, _("Anyboard"), _("Set up anyboard"),
         _("Disable anyboard")),
    )

    for board, name, set_up, disable in boards:
        board_config, board_found = await get_board_config(ctx, board)
        embed.add_field(name=name, value=board_config, inline=False)

        if board_found:
            items.append(create_button(label=disable,
                                       style=discord.ButtonStyle.primary))
        else:
            items.append(create_button(label=set_up,
                                       style=discord.ButtonStyle.success))

    ###########################################################################

    # Show debate config

    debate_settings = await get_debate_settings(self, ctx)

    if not debate_settings:
        debate_config = _("Not set.")
        items.append(create_button(label=_("Set up debate"),
                                   style=discord.ButtonStyle.success))

    else:
        debate_config = _("Debates will happen in {debate_channel}, and "
                          "moderated by {debate_mod_role}.")
        debate_config = debate_config.format(
            debate_channel=debate_settings[0].mention,
            debate_mod_role=debate_settings[1].mention
        )
        items.append(create_button(label=_("Disable debate"),
                                   style=discord.ButtonStyle.primary))

    embed.add_field(name=_("Debate"), value=debate_config, inline=False)

    ###########################################################################

    view = create_view(ctx, items=items, timeout=10)

    view.message = await ctx.send(embed=embed, view=view)
    await view.wait()

    if view.value is None:
        return

    elif view.value.startswith((_("Change mute role"), _("Set mute role"))):
        success = await set_mute_role(self, ctx)

    elif view.value.startswith(_("Set up deletboard")):
        success = await enable_board(self, ctx, DELETBOARD)

    elif view.value.startswith(_("Disable deletboard")):
        success = await disable_board(self, ctx, DELETBOARD)

    elif view.value.startswith(_("Set up anyboard")):
        success = await enable_board(self, ctx, ANYBOARD)

    elif view.value.startswith(_("Disable anyboard")):
        success = await disable_board(self, ctx, ANYBOARD)

    elif view.value.startswith(_("Set up debate")):
        success = await enable_debate(self, ctx)

    elif view.value.startswith(_("Disable debate")):
        success = await disable_debate(self, ctx)

    else:
        fail = _("This was unexpected... Please report in the meta server!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if success:
        await view.message.delete()
        await vinyaasa(self, ctx)
# End of vinyaasa()


# End of file
