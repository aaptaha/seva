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
from io import BytesIO
import re
from typing import Optional, Union

# Import external dependencies
from PIL import Image  # Pillow

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import components of this command
from .initial_checks import initial_checks
from .if_static_emoji import if_static_emoji
from .compress_emoji import compress_emoji
from .image_format import get_image_format
from .check_for_slots import slot_available
from .get_from_url import get_from_url


# Define strings to use later
DESCRIPTION_AE = """
Add custom emojis to be used in the server.

You can do anyone of the following to add an emoji (filesize ≤ 256 kiB):
• Upload the media yourself
• Use custom emojis (or their IDs)
• Use URL of a media (image/gif)

Supported file types are JPEG, PNG, GIF, and WebP.

Uploaded file (the first one if >1), if there, will be used over others.
If both custom emoji and URL is supplied, the first occurence will be used.

Usage: `/aa add_emoji <name of emoji> <URL or emoji> <optional arguments>`
Name of emoji should be at least 2 characters long.

The optional arguments are (to be used without quotes):
• `--static`/`--स्थिर` to denote a static emoji (default mode).
• `--animated`/`--चलन` to denote an animated emoji.

If you use a custom emoji, use a correct file, or supply an emoji's Discord \
link, you don't need to specify them. If you use any other URL or file \
for adding animated emoji, you must specify `--animated`. Otherwise \
`--static` is default anyways.


Examples: ```
/aa add_emoji lol https://www.example.com/some_image.jpg
/aa add_emoji lol --> (Here image is uploaded by user)
/aa add_emoji lol :jordar: --> (Here a custom emote is used)
/aa add_emoji kek https://www.example.com/some_image.gif --animated
/aa add_emoji haha 848450418119747 --> (Here ID of custom emoji is used)
```\

Both me and you need the `manage emojis` permission to use this command.

Cooldown: 5 seconds serverwide.
"""


# Command decorators
@commands.cooldown(1, 5, commands.BucketType.guild)
@commands.command(
    name="add_emoji",
    description=DESCRIPTION_AE,
    brief="Add new emotes!",
    aliases=["ae", "इमोजी_जोड़ें", "ઇમોજી_ઉમેરો", "ಎಮೋಜಿ_ಸೇರಿಸು"]
)
@commands.has_permissions(manage_emojis=True)
@commands.guild_only()
# Command definition starts
async def emoji_daalo(
    self, ctx: commands.Context,
    name: str = None,
    emoji: Union[discord.Emoji, discord.PartialEmoji, int, str] = None,
    *,                                              # Emoji / ID / URL
    emoji_type: str = None,
    from_another_command: bool = False,
    custom_reason: str = None
) -> Optional[discord.Emoji]:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    checks_passed, name = await initial_checks(ctx, name, emoji, fool)
    if not checks_passed:
        return  # Intial checks failed

    static_emoji = if_static_emoji(ctx, emoji_type, emoji)
    if static_emoji is None:  # Only if the type isn't determined till now
        await ctx.send(_("Assuming a static emoji."))
        static_emoji = True

    # Check if slots available
    if not slot_available(ctx, static_emoji):
        no = _("I cannot add more emojis since server's emoji slots are full.")
        await ctx.send(embed=create_embed(ctx, error=True, description=no))
        return

    def sanitise_error(error: str) -> str:
        """Removes object location from error string"""
        return re.sub("<.*object at 0x[0-9a-f]{2,}>", "<object>", error)
    # End of sanitise_error

    # If an exisitng custom emoji is given, use its attributes
    if isinstance(emoji, (discord.Emoji, discord.PartialEmoji)):
        if (
            isinstance(emoji, discord.PartialEmoji)
            and emoji.is_unicode_emoji()
        ):  # This is a default emoji
            # This shouldn't happen because normal emojis are passed as str
            await ctx.send(_("This is a default emoji. Why even bother?"))
            return
        # else it is a custom emoji

        emoji_asset = await emoji.read()
        size_of_emoji = len(emoji_asset)

        if size_of_emoji <= 262144:  # 256*1024
            # We are done
            emoji_image = emoji_asset
        else:
            # Optimise/compress it with gifsicle or pngquant
            compressed, emoji_image = await compress_emoji(ctx, static_emoji,
                                                           emoji_asset)
            if not compressed:
                return

    # If not a PartialEmoji, see if attachments are given
    elif ctx.message.attachments:
        # Check number of attachments, and point out to use only the first one
        if len(ctx.message.attachments) > 1:
            await ctx.send(_("Using the first attachment."))

        attachment = ctx.message.attachments[0]

        if attachment.size > 262144:  # 256*1024 B = 256 kiB
            fail = _("File size > 256 kiB!\nEmoji assets can't be larger!")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
            return

        # Read the original file, as the cached one from Discord's media
        # proxy is converted to WebP.
        emoji_image = await attachment.read()

        # Check the file itself (like for URLs below), as the type Discord
        # tells for an attachment can be wrong. Discord allows WebP emojis.
        image_format = get_image_format(emoji_image)

        if image_format not in ("JPEG", "PNG", "GIF", "WEBP"):
            no = _("Invalid image file!")
            no += "\n• " + _("Static emoji filetype must be JPEG/PNG!")
            no += "\n• " + _("Animated emoji filetype must be GIF!")
            no += "\n\n" + _("This file is: {type}").format(
                type=image_format or attachment.content_type
            )
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return

    # If not a PartialEmoji and no attachments, it's an ID or a URL
    else:
        check_size = True  # To check if size is under 256 kiB
        id_provided = False

        if isinstance(emoji, int):
            url = f"https://cdn.discordapp.com/emojis/{emoji}"
            url += ".png" if static_emoji else ".gif"
            check_size = False  # discord's emoji endpoint, we'll compress
            id_provided = True

        else:  # isinstance(emoji, str)
            url = emoji
            if url.startswith("https://cdn.discordapp.com/emojis/"):
                check_size = False  # Same reason as above

        success, emoji_image = await get_from_url(
            ctx, url, sanitise_error, check_size=check_size,
            id_provided=id_provided
        )

        if not success:
            return

        # Check filetype and verify for the given mode of operation.
        # WebP (like in Discord's media links) can be static or animated.
        image_format = get_image_format(emoji_image)
        if static_emoji:
            if image_format not in ("JPEG", "PNG", "WEBP"):
                fail = _("Invalid image file!") + " "
                fail += _("Static emoji filetype must be JPEG/PNG!")
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=fail))
                return
        else:
            if image_format not in ("GIF", "WEBP"):
                fail = _("Invalid image file!") + " "
                fail += _("Animated emoji filetype must be GIF!")
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=fail))
                return

        if not check_size:
            # Optimise/compress it with gifsicle or pngquant
            compressed, emoji_image = await compress_emoji(ctx, static_emoji,
                                                           emoji_image)
            if not compressed:
                return
    # End of fetching

    # Check if the image is good by doing one operation on it. The image is
    # None if opening it fails.
    image = None
    try:
        Image.Image.verify(Image.open(BytesIO(emoji_image)))
        image = Image.open(BytesIO(emoji_image))
        image.transpose(Image.FLIP_LEFT_RIGHT)
    except Exception as e:
        fail = (_("Invalid image file! If truncated, make sure size < 256kiB.")
                + "\n```" + _("Error:") + "\n" + sanitise_error(str(e))
                + "\n```")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return
    finally:
        # Close the unneeded image
        if image is not None:
            image.close()

    # Add the emoji

    if from_another_command and custom_reason is not None:
        reason = custom_reason
    else:
        # Not translating reason which is recorded in audit logs
        reason = f"New emoji added by {ctx.author.name}."
    success = False
    dev_docs = "https://discord.com/developers/docs"
    title, description, footer_action = None, None, None  # For embed

    try:
        emoji = await asyncio.wait_for(
            ctx.guild.create_custom_emoji(
                name=name, image=emoji_image, reason=reason),
            timeout=10
        )

    except asyncio.TimeoutError:
        if from_another_command:
            # Other commands might handle this. For eg. copy_emojis --import
            raise
        # else we continue making our embed
        description = _("Timed out! I'm probably ratelimited here.")
        description += "[" + _("Maybe 50/h. Blame Discord.")
        description += f"]({dev_docs}/resources/emoji)"  # Made a md hyperlink

    except discord.Forbidden:
        description = _("An error occurred. Try again. (Forbidden 403)")

    except discord.HTTPException as e:
        description = _("An error occurred. Try again. (Code {code})")
        description = description.format(code=e.code)
        if e.code == 30008:
            description += "\n" + _("Slots are full.")
        else:
            description += "\n[" + _("Check this link for more info on code.")
            description += f"]({dev_docs}/topics/opcodes-and-status-codes)"

    else:
        success = True
        title = _("New emoji added!")
        description = str(emoji)
        footer_action = _("Added")

    if from_another_command and success:
        return emoji  # Return the emoji

    embed = create_embed(ctx, title=title, description=description,
                         error=(not success), no_donate_str=True,
                         footer_action=footer_action)
    await ctx.send(embed=embed)

    if success:
        await ctx.send(description)  # Sends the newly added emoji
# End of emoji_daalo()


# End of file
