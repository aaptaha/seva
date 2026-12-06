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

# Import the create db command
from Aaptaha.Events.OnGuildJoin.create_db import panjikrta

# Import discord.py stuff
from discord.ext import commands

# Import translator
from Factory.translator import anuvaadak


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.guild)
@commands.command(
    name="recreate_db",
    description="Refresh/recreate the server database to fix problems.",
    brief="Refresh or recreate the database.",
    aliases=[
        "refresh_db", "दत्तांशनिधि_पुनः_निर्माण", "पुनरादान",
        "દત્તાંશનિધિ_પુનઃ_નિર્માણ", "પુનરાદાન",
        "ದತ್ತಾಂಶನಿಧಿ_ಪುನರ್ನಿರ್ಮಾಣ", "ಪುನರಾದಾನ"
    ]
)
@commands.has_permissions(administrator=True)
@commands.guild_only()
# Command definition starts
async def firse_banao(self, ctx: commands.Context) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    try:
        await panjikrta(self.bot, ctx.guild, recreate=True)
    except Exception as e:
        await ctx.send(_("Something happened.\n{error}").format(error=e))
    else:
        await ctx.send(_("Successfully refreshed/recreated database!"))
# End of firse_banao()


# End of file
