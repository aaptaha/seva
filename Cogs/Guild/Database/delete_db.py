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

# Import external dependencies
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext import commands

# Import translator
from Factory.translator import anuvaadak

# Import global helper functions
from Sahaayaka.remove_folder import aio_rmtree


# Command decorators
@commands.cooldown(3, 1296000, commands.BucketType.guild)  # 15*24*60*60
@commands.command(
    name="delete_db",
    description=("Delete the server database. You'll get a reversed string "
                 "of your command invocation which you have to spam."),
    brief="Delete DB. Allowed thrice per fortnight.",
    aliases=[
        "दत्तांशनिधि_हटाओ", "db_hatao", "દત્તાંશનિધિ_હટાવો",
        "ದತ್ತಾಂಶನಿಧಿ_ಅಳಿಸು"
    ]
)
@commands.has_permissions(administrator=True)
@commands.guild_only()
# Command definition starts
async def db_hatao(self, ctx: commands.Context) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Path for all database files
    path = f"./Dattaamshanidhi/{ctx.guild.id}"

    # Check if path exists
    if not await asyncos.path.isdir(path):
        await ctx.send(_("There are no exisiting databases for this "
                         "server."))
        return

    # Prevent accidental or memey people
    rev = f"{ctx.prefix}{ctx.invoked_with}"[::-1]
    spam = _("Spam {rev}, having max interval of 2 seconds.")
    await ctx.send(spam.format(rev=rev))
    await ctx.send(_("Don't worry, you've 5s to copy. Hope you've read help."))
    await asyncio.sleep(5)

    # Variable and function to use later
    count = 0

    def check(message: discord.Message) -> bool:
        return message.author == ctx.author and message.content == rev

    # Spam five times, else don't delete
    while count <= 5:
        try:
            await self.bot.wait_for("message", check=check, timeout=5)
        except asyncio.TimeoutError:
            await ctx.send(_("So you're messing around. Nice. Get lost."))
            break
        else:
            await ctx.send("hmm" + count*count*"mm")  # hmmmmmmmmmmmmm sending
            count += 1
    # If someone successfully spams 5 times
    else:
        try:
            # Close the database connection and remove the connection from dict
            await self.bot.close_sqlite_conn(ctx.guild.id)

            # Delete the guild folder at path
            await aio_rmtree(path)

        except Exception as e:
            await ctx.send(_("Something happened.\n{error}").format(error=e))
        else:
            await ctx.send(_("Successfully deleted database!"))
# End of db_hatao()


# End of file
