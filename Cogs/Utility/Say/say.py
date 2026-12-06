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
from typing import Optional

# Import external dependencies
import aiohttp

# Import discord.py stuff
from discord import Embed
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


DESCRIPTION_SAY = """
Make bot say something (uses embeds). Available flags are:

`--title`/`--शीर्षक`/`--શીર્ષક`/`--ಶೀರ್ಷಿಕೆ` for setting title (max. 256 \
characters).

`--description`/`--desc`/`--body`/`--उल्लेख`/`--વર્ણન`/`--ವಿವರಣೆ` for \
setting description/body text.

`--footer`/`--पादक`/`--પાદલેખ`/`--ಅಡಿಬರಹ` for setting footer text.

`--colour`/`--color`/`--रङ्ग`/`--રઙ્ગ`/`--ಬಣ್ಣ` for setting colour of the \
embed.
Specify the integer value of colour, in hex or otherwise. No/invalid value \
will default to random choice of colours from the tricolour.

`--image`/`--चित्र`/`--ચિત્ર`/`--ಚಿತ್ರ` for setting image* (supports both \
uploads and links).

`--thumbnail`/`लघुचित्र`/`--લઘુચિત્ર`/`--ಲಘುಚಿತ್ರ` for setting thumbnail* \
(supports both uploads and links).

People with manage messages permission won't have their name show up on the \
footer, so this command can be used for rules, announcements, etc., \
or just for fun like always.

* Use these flags at the end. Anything after these flags will not be shown \
in the embed. This is to ensure that URLs are parsed correctly. Also, total \
maximum upload size is 8 MiB normally, or more for boosted servers. So, if \
both image and thmbnail are uploaded, there's a cap of half the maximum limit \
to each. Otherwise either's size can be of the maximum allowed limit.

Cooldown: 10 seconds
"""


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.member)
@commands.command(
    name="say",
    description=DESCRIPTION_SAY,
    brief="Make me say!",
    aliases=["बोलो", "બોલો", "ಹೇಳು"]
)
@commands.guild_only()
# Command definition starts
async def bolo(
    self, ctx: commands.Context,
    *,
    text: str = None,
    return_embed: bool = False
) -> Optional[Embed]:
    # return_embed is for use in `welcome` cmd. It can't be set when using cmd
    # via Discord, as True will become a string and hence a part of text.
    _ = anuvaadak(source=__file__, ctx=ctx)

    if text is None:
        fail = _("What to say? Can't speak nothing!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # title, description, footer, colour, image, thumbnail
    fields = [None, None, None, None, None, None]
    previous_field_index = None

    # Replace alternate flags to standard ones mentioned above
    to_replace = (
        ("--शीर्षक", "--title"),
        ("--body", "--description"),
        ("--उल्लेख", "--description"),
        ("--पादक", "--footer"),
        ("--color", "--colour"),
        ("--रङ्ग", "--colour"),
        ("--चित्र", "--image"),
        ("--लघुचित्र", "--thumbnail"),
        ("--શીર્ષક", "--title"),
        ("--વર્ણન", "--description"),
        ("--પાદલેખ", "--footer"),
        ("--રઙ્ગ", "--colour"),
        ("--રંગ", "--colour"),
        ("--ચિત્ર", "--image"),
        ("--લઘુચિત્ર", "--thumbnail"),
        ("--ಶೀರ್ಷಿಕೆ", "--title"),
        ("--ವಿವರಣೆ", "--description"),
        ("--ಅಡಿಬರಹ", "--footer"),
        ("--ಬಣ್ಣ", "--colour"),
        ("--ಚಿತ್ರ", "--image"),
        ("--ಲಘುಚಿತ್ರ", "--thumbnail")
    )
    for replace_tuple in to_replace:
        text = text.replace(*replace_tuple)

    # Replace --desc too, only as a whole word, since --description starts
    # with it as well.
    text = re.sub(r"--desc\b", "--description", text)

    # Set the fields / values (and do not append the flags to the set string)
    if not any(i in text for i in ("--title", "--description",
                                   "--footer", "--colour")):
        # No flags, set everything in description
        fields[1] = text
    else:
        for index, split_text in enumerate(text.split("--")):

            if split_text[:5] == "title":
                fields[0] = split_text[5:]
                previous_field_index = 0

            elif split_text[:11] == "description":
                fields[1] = split_text[11:]
                previous_field_index = 1

            elif split_text[:6] == "footer":
                fields[2] = split_text[6:]
                previous_field_index = 2

            elif split_text[:6] == "colour":
                try:
                    fields[3] = int(split_text[6:].replace("#", "0x"), 0)
                except ValueError:
                    pass
                previous_field_index = None  # -- won't be there in between

            elif split_text[:5] == "image" or split_text[:9] == "thumbnail":
                # Will handle later
                continue

            elif previous_field_index is not None:
                # No field, so append to previous one
                fields[previous_field_index] += "--" + split_text

            elif split_text and index == 0:  # Not empty, and index == 0
                # Can happen when no title and description flags given, but
                # colour is given. There can be many other instances too.
                previous_field_index = 1
                fields[previous_field_index] = split_text
        # End of for loop

    if fields[0] is not None and len(fields[0]) > 256:
        fail = _("Title too big. Max 256 chars only. Forgot to use `--body`?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    files = []  # To store discord.File objects for sending

    # Check for image and/or thumbnail flags
    if "--image" in text or "--thumbnail" in text:

        # Supported image types
        valid_types = ("image/jpeg", "image/png", "image/gif", "image/webp")

        # If description is just the text, then remove the flags/options
        if fields[1] == text:
            fields[1] = ""
            for index, split_text in enumerate(text.split("--")):
                if split_text[:5] == "image" or split_text[:9] == "thumbnail":
                    break
                else:
                    # NB: Don't add -- before first / 0th element
                    fields[1] += ("--" if index else "") + split_text

        # If no attached files are there, check for URLs
        if not ctx.message.attachments:
            # Extract URLs
            for split_text in text.split("--"):
                part = split_text.split(' ', 1)[0]
                if part == "image":
                    fields[4] = split_text[6:].strip()
                elif part == "thumbnail":
                    fields[5] = split_text[10:].strip()

            # Validate URLs
            try:
                async with aiohttp.ClientSession() as session:
                    for url in (fields[4], fields[5]):
                        if url is None:
                            continue  # Skip it
                        elif not url.startswith(("https://", "http://")):
                            url = "https://" + url
                        async with session.head(url) as resp:
                            if resp.status != 200:
                                fail = _("Invalid URL (`{url}`) for the "
                                         "image/thumbnail. ({status}, "
                                         "{reason})")
                                fail = fail.format(
                                    url=url,
                                    status=resp.status,
                                    reason=resp.reason
                                )
                                await ctx.send(embed=create_embed(
                                    ctx, error=True, description=fail
                                ))
                                return
                            # else:
                            if resp.headers["Content-Type"] not in valid_types:
                                fail = _("Filetype not supported for images.")
                                await ctx.send(embed=create_embed(
                                    ctx, error=True, description=fail
                                ))
                                return

            except Exception as e:
                fail = _("Error while connecting to `{url}` !").format(url=url)
                fail += "\n```\n" + str(e) + "\n```"
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=fail))
                return

        # Else if attachments are there
        else:
            if "--image" in text and "--thumbnail" in text:
                if len(ctx.message.attachments) < 2:
                    fail = _("Should be 2 attachments (image and thumbnail).")
                    await ctx.send(embed=create_embed(ctx, error=True,
                                                      description=fail))
                    return
                elif len(ctx.message.attachments) > 2:
                    await ctx.send(_("Using the first two attachments."))

                fields[4] = ctx.message.attachments[0]
                fields[5] = ctx.message.attachments[1]

            elif "--image" in text:
                fields[4] = ctx.message.attachments[0]
                if len(ctx.message.attachments) > 1:
                    await ctx.send(_("Using the first attachment."))

            else:  # "--thumbnail" in text
                fields[5] = ctx.message.attachments[0]
                if len(ctx.message.attachments) > 1:
                    await ctx.send(_("Using the first attachment."))

            # Verify that the files are actually images
            for file in (fields[4], fields[5]):
                if file is not None and file.content_type not in valid_types:
                    fail = _("Filetype not supported for images.")
                    await ctx.send(embed=create_embed(ctx, error=True,
                                                      description=fail))
                    return

            if ctx.guild is None:
                max_upload_size = 8388608  # 8 MiB
            else:  # Since boosting can increase limits
                max_upload_size = ctx.guild.filesize_limit

            if fields[4] is not None and fields[5] is not None:
                max_upload_size /= 2  # Half for each file

            # The embed refers to the files by name, so give them our own
            # names. Both can have the same name (like image.png when pasted),
            # and Discord changes names having spaces etc., breaking the links.

            if fields[4] is not None:
                if fields[4].size > max_upload_size:
                    await ctx.send(_("Image's file size is too large!"))
                    return
                extension = fields[4].content_type.split("/")[1]
                fields[4] = await fields[4].to_file(
                    filename=f"image.{extension}"
                )
                files.append(fields[4])
                fields[4] = f"attachment://{fields[4].filename}"

            if fields[5] is not None:
                if fields[5].size > max_upload_size:
                    await ctx.send(_("Thumbnail's file size is too large!"))
                    return
                extension = fields[5].content_type.split("/")[1]
                fields[5] = await fields[5].to_file(
                    filename=f"thumbnail.{extension}"
                )
                files.append(fields[5])
                fields[5] = f"attachment://{fields[5].filename}"

    if not files:  # Empty list
        files = None

    # Allow those with manage messages to send without footer
    if ctx.channel.permissions_for(ctx.author).manage_messages:
        embed = create_embed(title=fields[0], description=fields[1],
                             footer=fields[2], color=fields[3],
                             image=fields[4], thumbnail=fields[5])
    else:
        if fields[2] is not None:
            fields[2] = "+" + fields[2]  # For appending, + is needed.
        embed = create_embed(ctx, title=fields[0], description=fields[1],
                             footer_action=_("Said"), footer=fields[2],
                             color=fields[3], image=fields[4],
                             thumbnail=fields[5])

    # Check Discord's limits for embeds (the title is checked above). Slash
    # commands allow longer text than messages, so these can be crossed.
    if (
        len(embed.description or "") > 4096
        or len(embed.footer.text or "") > 2048
        or len(embed) > 6000
    ):
        fail = _("Too long! Body can have at most 4096 characters, footer "
                 "2048, and all text together 6000.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    await ctx.send(files=files, embed=embed)

    if return_embed:
        return embed
# End of bolo()


# End of file
