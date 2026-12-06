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
from typing import Optional

# Import discord.py stuff
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def export_emojis(
    self,
    ctx: Context,
    guild_id: Optional[int],
    fool: str
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Since the cooldown is high, we will reset the cooldown if the checks do
    # not pass, as it would be frustrating to the end user if we don't do so.

    # Check if user already there in the cache
    if (
        ctx.author.id in self.copy_emoji_cache
        or ctx.author.id in self.copy_emoji_user_cache
    ):
        if (
            # The user can be only in the user cache, so check that first
            ctx.author.id in self.copy_emoji_user_cache
            or self.copy_emoji_cache[ctx.author.id][2]  # True => Importing
        ):
            fail = _("{fool}, importing already in other server. Be patient.")
        else:
            fail = _("{fool}, already ran export command in another server!")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        ctx.command.reset_cooldown(ctx)
        return

    # Now, check if guild_id is given and is valid

    if len(ctx.guild.emojis) == 0:
        fail = _("Lol {fool}, no custom emojis here!\nIf opened picker...")
        fail = fail.format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        ctx.command.reset_cooldown(ctx)
        return

    if guild_id is None:
        fail = _("{fool}, export to server only.\nGive ID. Use `server` cmd.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        ctx.command.reset_cooldown(ctx)
        return

    # Get the guild object
    guild = self.bot.get_guild(guild_id)

    if guild is None:
        fail = _("Either I'm not in server, or server ID {ID} doesn't exist")
        fail = fail.format(ID=guild_id)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        ctx.command.reset_cooldown(ctx)
        return

    # Store in the TTLCache
    # List has the form [destination, source, if an import is in progress]
    self.copy_emoji_cache[ctx.author.id] = [guild_id, ctx.guild.id, False]

    ok = _("Now run `import` in {server} under 1m. Hope you've read help.")
    ok = ok.format(server=guild.name)
    await ctx.send(embed=create_embed(ctx, title=_("Okay!"), description=ok))
    ctx.command.reset_cooldown(ctx)
# End of export_emojis()


# End of file
