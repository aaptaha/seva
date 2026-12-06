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
from typing import Optional, Union

# Import discord.py stuff
import discord
from discord.ext.commands import Context


def if_static_emoji(
    ctx: Context,
    emoji_type: Optional[str],
    emoji: Union[discord.Emoji, discord.PartialEmoji, int, str]
) -> Optional[bool]:

    if isinstance(emoji, (discord.Emoji, discord.PartialEmoji)):
        return not emoji.animated

    if isinstance(emoji, str):
        if emoji.startswith("https://cdn.discordapp.com/emojis/"):
            return not emoji.split("?")[0].endswith("gif")

    if emoji_type is not None:  # Check for emoji type if supplied
        emoji_type = emoji_type.split(" ")[0]
        if emoji_type in ("--static", "--स्थिर", "--સ્થિર", "--ಸ್ಥಿರ"):
            return True
        elif emoji_type in ("--animated", "--चलन", "--ગતિમાન", "--ಚಲಿತ"):
            return False

    # If someone decides to upload file, then `emoji` can serve as the flag
    # See the definition of the command's function
    if ctx.message.attachments:
        content_type = ctx.message.attachments[0].content_type

        # WebP is usually static (animated ones are rare)
        if content_type in ("image/jpeg", "image/png", "image/webp"):
            return True
        elif content_type == "image/gif":
            return False
        elif emoji in ("--static", "--स्थिर", "--સ્થિર", "--ಸ್ಥಿರ"):
            return True
        elif emoji in ("--animated", "--चलन", "--ગતિમાન", "--ಚಲಿತ"):
            return False

    # Can't determine type
    return None
# End of if_static_emoji()


# End of file
