"""
Copyright (C) 2026  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.wip import send_wip


# Command decorators
@commands.command(
    name="foot",
    description=(
        "Kick someone, in jest (not out of the server).\n\n"
        "Work in progress, coming soon!"
    ),
    brief="Kick someone!",
    aliases=["पदाघात", "लात", "પદાઘાત", "લાત", "ಪಾದಾಘಾತ", "ಒದೆ"]
)
@commands.guild_only()
# Command definition starts
async def laat(self, ctx: commands.Context) -> None:
    # Not made yet, so say so.
    await send_wip(ctx)
# End of laat()


# End of file
