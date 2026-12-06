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
from io import BytesIO
from typing import Union

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="delete_emoji",
    description=("Delete a custom emoji from your server.\n"
                 "Use /aa delete_emoji :emoji:\n"
                 "Cooldown: 5 seconds serverwide"),
    brief="Delete an emoji",
    aliases=["de", "इमोजी_हटाओ", "ઇમોજી_હટાવો", "ಎಮೋಜಿ_ಅಳಿಸು"]
)
@commands.cooldown(1, 5, commands.BucketType.guild)
@commands.has_permissions(manage_emojis=True)
@commands.guild_only()
# Command definition starts
async def emoji_hatao(
    self, ctx: commands.Context,
    emoji: Union[discord.Emoji, str] = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check if bot can actually add emojis
    if not ctx.guild.me.guild_permissions.manage_emojis:
        fail = _("{fool} mod, give `manage emojis` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if emoji is supplied
    if emoji is None:
        fail = _("What are you deleting?\nWhy do you have emoji permissions?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if the custom emoji belongs to the server
    if isinstance(emoji, str) or emoji.guild_id != ctx.guild.id:
        fail = _("Nice try, but I'm not Thanos.\n"
                 "Try next time with __this server's__ custom emojis.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # To send the emoji png (gif if animated) incase someone wants to re-add it
    filename = f"{emoji.name}" + (".gif" if emoji.animated else ".png")
    emoji_img = discord.File(fp=BytesIO(await emoji.read()),
                             filename=filename)

    try:
        await emoji.delete(reason=f"{ctx.author.name} deleted :{emoji.name}:.")
    except discord.Forbidden:
        fail = _("An error occurred. Try again __later__.\n(Forbidden 403)")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    except discord.HTTPException as e:
        fail = _("An error occurred. Try again __later__.\n(Code {code})")
        fail = fail.format(code=e.code)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    except Exception as e:
        fail = (_("An error occurred. Try again __later__.")
                + f"\n```\n{e}\n```")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    else:
        # TRANSLATORS: The following strings are for embeds.
        title = _("{emoji_name} is now deleted!").format(emoji_name=emoji.name)
        deleted = create_embed(ctx, title=title, footer_action=_("Deleted"),
                               image=f"attachment://{filename}")
        tip = _("Tip: The `add_emoji` command adds new emotes!")
        await ctx.send(content=tip, embed=deleted, file=emoji_img)
# End of emoji_hatao()


# End of file
