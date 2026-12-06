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
import aiosqlite

# Import discord.py stuff
from discord.ext.commands import Context

# Import factory functions
from Factory.ask import ask_role
from Factory.translator import anuvaadak


async def set_mute_role(self, ctx: Context) -> bool:
    """Set mute role."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Ask for the role with a menu
    role = await ask_role(
        ctx,
        _("Please pick the role which you would like to set as the mute "
          "role, under 30 seconds."),
        timeout=30,
        timeout_content=_("You're too slow, bruhh...")
    )

    if role is None:
        return False

    try:
        await self.bot.execute_sql(
            "UPDATE config SET value=? WHERE setting=?;",
            params=(role.id, "mute"), guild_id=ctx.guild.id
        )
    except aiosqlite.Error:
        await ctx.send(_("Error in database! Reinvite or use "
                         "`recreate_db`."))
        return False

    await self.bot.commit_sql_transaction(ctx.guild.id)
    return True
# End of set_mute_role()


# End of file
