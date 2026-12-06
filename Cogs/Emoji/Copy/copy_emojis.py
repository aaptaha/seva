"""
Copyright (C) 2020  Gouenji Shuuya <aaptaha@gmail.com>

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
from typing import Optional

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import components of this command
from .export_emojis import export_emojis
from .import_emojis import import_emojis


DESCRIPTION_CE = """
Copy the entire set of custom emojis from a server (say A) to another (say B).

You first have to run this command in the source server, i.e., in A, with \
`export`/`निर्यात`/`નિકાસ`/`ನಿರ್ಯಾತ` flag and then the ID of the destination \
server.

For example: `/aa copy_emojis export 84482464826420654 <-- (ID of B)`

Then you have to run this command in the destination server, i.e., in B, with \
the `import`/`आयात`/`આયાત`/`ಆಯಾತ` flag, under 1 minute of `export`.

For example: `/aa copy_emojis import`, `/आ इमोजी_प्रतिलिपि आयात`, or \
`/આ ઇમોજી_પ્રતિલિપિ આયાત`.

Aaptaha must be there in both the servers with manage emoji permission.

You must have manage emoji permission in both servers.

The destination server should have adequate space to accomodate all the \
emojis from source. That is, if A has 50 emojis, then B must have 50 emoji \
slots empty for all the emojis from A to be there.

If the destination doesn't have enough slots, then Aaptaha will add as much \
emojis as it can.

Note that static and animated emojis have separate slot management. Thus a \
normal level 0 server can have 50 static emojis + 50 animated emojis.

You can get a server's ID and emoji count from `server` command.

Due to Discord limitations, Aaptaha can add only 50 emojis in an hour. If \
there are more than 50 emotes, the process will pause after first 50 emojis \
and then resume after an hour.

In order to prevent API abuse:
    - One emoji will be added per second.
    - The cooldown is 60 minutes per server.

Exporting, and some common errors won't cause cooldown!

Only those emojis will be added which are accessible by both Aaptaha and the \
user.
"""


# Command decorators
@commands.command(
    name="copy_emojis",
    description=DESCRIPTION_CE,
    brief="Copy emojis to other servers",
    aliases=["इमोजी_प्रतिलिपि", "ઇમોજી_પ્રતિલિપિ", "ಎಮೋಜಿ_ಪ್ರತಿಲಿಪಿ"]
)
@commands.cooldown(1, 3600, commands.BucketType.guild)
@commands.guild_only()
# Command definition starts
async def emoji_pratilipi(
    self, ctx: commands.Context,
    mode: Optional[str],
    guild_id: Optional[int]
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check for required permissions
    if not ctx.guild.me.guild_permissions.manage_emojis:
        fail = _("{fool} mod, give `manage emojis` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        ctx.command.reset_cooldown(ctx)
        return

    if not ctx.guild.me.guild_permissions.add_reactions:
        fail = _("{fool} mod, give `add reaction` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        ctx.command.reset_cooldown(ctx)
        return

    if mode in ("export", "निर्यात", "નિકાસ", "ನಿರ್ಯಾತ"):
        await export_emojis(self, ctx, guild_id, fool)
    elif mode in ("import", "आयात", "આયાત", "ಆಯಾತ"):
        await import_emojis(self, ctx, fool)
    else:
        # Since the cooldown is high, we will reset the cooldown if the checks
        # don't pass, as it would be frustrating to the user if we don't do so.
        fail = _("You have to either `export` to a server or `import`.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        ctx.command.reset_cooldown(ctx)
        return
# End of emoji_pratilipi()


# End of file
