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
import re
from typing import Union

# Import external dependencies
import aiohttp

# Import discord.py stuff
from discord.utils import get
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="enlarge_emoji",
    description=("Get asset of :emoji:.\n Has same flags as add_emoji. "
                 "Use `--animated`/`--चलन`/`--ગતિમાન`/`--ಚಲಿತ` for animated "
                 "emoji "
                 "IDs.\n"
                 "Cooldown: 5 seconds"),
    brief="Get the image/gif of emoji (in most cases it's enlarged)",
    aliases=[
        "emoji", "emote", "e", "ee", "se", "ce", "इमोजी", "इ",
        "ઇમોજી", "ઇ",
        "ಎಮೋಜಿ", "ಎ"
    ]
)
@commands.cooldown(1, 5, commands.BucketType.member)
@commands.guild_only()
# Command definition starts
async def enlarge_emote(
    self, ctx: commands.Context,
    emoji: Union[int, str] = None,
    emoji_type: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    # A common error
    async def where_is_the_emoji(ctx):
        fail = _("Where's the __custom__ emoji (or its ID) to enlarge?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    # End of where_is_the_emoji()

    if emoji is None:
        await where_is_the_emoji(ctx)
        return

    # Check if emoji is actually a string of type <:name:id> or <a:name:id>
    # Someone cannot randomly type any value for it, Discord won't allow
    if isinstance(emoji, str):
        # Emoji name can only have ASCII alphabets
        name_pattern = re.compile("[a-zA-Z0-9_]+")

        # Necessary conditions for a valid emoji request
        if (
            name_pattern.fullmatch(emoji[1:-1].replace(":", "")) is None
            or emoji.count(":") != 2
        ):
            await where_is_the_emoji(ctx)
            return

        # Check if user is requesting for an emoji he can't use due to no nitro
        # If the following conditional is false then it's anyways a valid emoji
        if (
            emoji.split(":")[0] not in ("<", "<a")
            or emoji.split(":")[2][-1] != ">"
            or not emoji.split(":")[2][:-1].isdigit()
        ):
            nitro_emoji = get(ctx.guild.emojis, name=emoji[1:-1])
            # [1:-1] to remove : delimiters (name would be like :name:)

            if (
                nitro_emoji is None  # If emoji not found
                or (  # Check if user can use the emoji
                    nitro_emoji.roles
                    and not set(nitro_emoji.roles).intersection(
                                                  set(ctx.author.roles))
                )
            ):
                await where_is_the_emoji(ctx)
            else:
                await ctx.send(content=nitro_emoji.url,
                               embed=create_embed(ctx, image=nitro_emoji.url))

            # We sent message either way
            return

    # Check if emoji is animated or static
    if isinstance(emoji, str):
        static_emoji = emoji.split(":")[0] != "<a"

    elif emoji_type is not None:
        if emoji_type in ("--static", "--स्थिर", "--સ્થિર", "--ಸ್ಥಿರ"):
            static_emoji = True
        elif emoji_type in ("--animated", "--चलन", "--ગતિમાન", "--ಚಲಿತ"):
            static_emoji = False
        elif isinstance(emoji, int):
            await ctx.send(_("Assuming a static emoji."))
            static_emoji = True

    elif isinstance(emoji, int):
        await ctx.send(_("Assuming a static emoji."))
        static_emoji = True

    else:
        fail = _("This shouldn't have happened. Can't determine emoji type :(")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Get emoji ID from the end of string and remove the trailing ">"
    emoji_id = emoji if isinstance(emoji, int) else emoji.split(":")[-1][:-1]
    url = f"https://cdn.discordapp.com/emojis/{emoji_id}"
    url += ".png" if static_emoji else ".gif"

    # Check if URL is valid in case ID is supplied
    # (since if str is given it is guarenteed the URL/image exists)
    if isinstance(emoji, int):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.head(url) as response:
                    if response.status != 200:
                        fail = _("Cannot find emoji with ID {emoji_id}!")
                        fail = fail.format(emoji_id=emoji_id)
                        fail += f"\n({response.status} {response.reason})"
                        await ctx.send(embed=create_embed(ctx, error=True,
                                                          description=fail))
                        return
        except Exception as e:
            no = _("An error occurred!") + f"\n```\n{e}\n```"
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return

    await ctx.send(content=url, embed=create_embed(ctx, image=url))
# End of emote()


# End of file
