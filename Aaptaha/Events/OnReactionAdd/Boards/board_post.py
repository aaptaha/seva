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

# Import standard library dependencies
import os
from typing import Optional
from urllib.parse import urlparse

# Import external dependencies
from emoji import demojize

# Import discord.py stuff
import discord

# Import factory functions
from Factory.embed import create_embed, shorten


def attachment_id_of(url: Optional[str]) -> Optional[int]:
    """
    Return the ID of the attachment if the URL is of a file uploaded on
    Discord, like https://cdn.discordapp.com/attachments/<channel>/<ID>/<name>
    """
    # Embeds can be without images
    if not url:
        return None

    # Split the URL, with path like ["", "attachments", channel, ID, name]
    parts = urlparse(url)
    path = parts.path.split("/")

    # Get the ID if it's of a file uploaded on Discord
    if (
        parts.netloc in ("cdn.discordapp.com", "media.discordapp.net")
        and len(path) == 5
        and path[1] in ("attachments", "ephemeral-attachments")
        and path[3].isdecimal()
    ):
        return int(path[3])

    return None
# End of attachment_id_of()


async def copy_embed_images(
    embeds: list[discord.Embed],
    attachments: dict[int, discord.Attachment],
    files: list[discord.File],
    size_left: int
) -> None:
    """
    Upload images of the embeds which were uploaded with the message (given
    as attachments by their IDs), adding them to files, since their links stop
    working when the message is deleted (and expire anyways). Others (like
    from websites, or other messages) stay as they are.
    """
    for index, embed in enumerate(embeds):
        for kind in ("image", "thumbnail"):
            # Get the attachment, if the image was uploaded with the message
            url = getattr(embed, kind).url
            attachment = attachments.get(attachment_id_of(url))

            # Only files uploaded with the message. Discord allows at most 10
            # files in a message, and they must be under the upload limit.
            if (
                attachment is None
                or len(files) >= 10
                or attachment.size > size_left
            ):
                continue

            # Name it ourselves, as the embed refers to it by name
            extension = os.path.splitext(attachment.filename)[1].lower()
            name = f"embed_{index}_{kind}{extension}"

            # Read it, or leave it as it is if that fails
            try:
                file = await attachment.to_file(filename=name)
            except discord.HTTPException:
                continue

            # Attach it
            files.append(file)
            size_left -= attachment.size

            # Make the embed use the attached one
            if kind == "image":
                embed.set_image(url=f"attachment://{name}")
            else:
                embed.set_thumbnail(url=f"attachment://{name}")
# End of copy_embed_images()


def get_board_channel(
    guild: discord.Guild,
    channel_id: int
) -> Optional[discord.TextChannel]:
    """
    Return the board's channel, if it's there (it can be deleted after
    setting up the board) and I can send in it. Else returns None.
    """
    channel = guild.get_channel(channel_id)
    if channel is None:
        return None

    # Messages are sent in embeds
    perms = channel.permissions_for(guild.me)
    if not (perms.send_messages and perms.embed_links):
        return None

    return channel
# End of get_board_channel()


async def send_cannot_delete(
    channel: discord.TextChannel,
    msg: discord.Message,
    error: Optional[discord.HTTPException] = None
) -> None:
    """
    Tell in the board's channel that deletboard couldn't delete the message,
    because of the missing permission (when there's no error), or the error.
    """
    # Why it couldn't be deleted, and what to do
    if error is None or isinstance(error, discord.Forbidden):
        why = ("Please give me the `Manage Messages` permission in "
               f"{msg.channel.mention}.")
    else:
        why = (f"Deleting failed (HTTP {error.status}). Please delete it "
               "yourself.")

    # Link to the message, as it's still there
    description = (f"Enough people reacted to [this message]({msg.jump_url}) "
                   f"by {msg.author.mention}, but I couldn't delete it.\n\n"
                   + why)

    await channel.send(embed=create_embed(
        error=True, no_donate_str=True, title="Couldn't delete!",
        description=description
    ))
# End of send_cannot_delete()


async def post_to_board(
    msg: discord.Message,
    emoji: discord.PartialEmoji,
    channel_id: int,
    *,
    delete: bool
) -> None:
    """
    Send the message (msg) in the board's channel, deleting it if asked to.
    If it can't be deleted, tell that in the board's channel instead.
    The emoji is the one which triggered the board.
    """
    content = msg.clean_content

    # The board's channel, if I can send there. Else nothing can be done.
    channel = get_board_channel(msg.guild, channel_id)
    if channel is None:
        return

    # For deletboard, I need to be able to delete the message. Else tell that
    # in the board's channel, instead of sending the message there.
    me = msg.guild.me
    if delete and not msg.channel.permissions_for(me).manage_messages:
        await send_cannot_delete(channel, msg)
        return

    # Embeds made by bots (like ours) are sent along as they are, at most 9,
    # since a message can have 10. They're copied, so that changing them later
    # doesn't change the message.
    original_embeds = [discord.Embed.from_dict(embed.to_dict())
                       for embed in msg.embeds if embed.type == "rich"]
    original_embeds = original_embeds[:9]

    # For other embeds (like link previews), add their description
    for embed in msg.embeds:
        if embed.type != "rich" and embed.description:
            content += "\n" + embed.description

    # Files uploaded with the message, by their IDs
    attachments_by_id = {attachment.id: attachment
                         for attachment in msg.attachments}

    # The ones used by its embeds are sent with those embeds (see
    # copy_embed_images()), and the rest are for our embed.
    used_by_embeds = {attachment_id_of(getattr(embed, kind).url)
                      for embed in msg.embeds
                      for kind in ("image", "thumbnail")}
    attachments = [attachment for attachment in msg.attachments
                   if attachment.id not in used_by_embeds]

    # Check if the message has attachments, and only send the first IMAGE
    image = False
    if attachments:
        # https://discordapp.com/developers/docs/reference#image-formatting
        # Determine if first attachment is image (see link for supported types)
        # by the filename's extension (the URL has more stuff after it)
        extn = os.path.splitext(attachments[0].filename)[1].lower()
        is_image = extn in (".png", ".jpg", ".jpeg", ".gif", ".webp")

        # It can be bigger than the server's upload limit (with Nitro), and
        # then it can't be sent again
        if is_image and attachments[0].size <= msg.guild.filesize_limit:
            # Image exists. The message is still there, so use the original
            # file (the cached one is converted to WebP). Name it ourselves,
            # as the embed refers to it by name, and Discord changes names
            # having spaces etc.
            image = True
            board_file = await attachments[0].to_file(filename=f"image{extn}")
        elif is_image:
            content += ("__                                         __\n"
                        "There was an image in this message which was too "
                        "big to send.")
        else:
            content += ("__                                         __\n"
                        "There was a file in this message which "
                        "was not an image.")

        # In case of multiple attachments
        if len(attachments) > 1:
            if image:
                content += "__                                         __"
            # Append the following commonly to both cases
            content += "\nThere were one or more files in this message."

    # Footer for embed indicating channel name. Discord shows the time it was
    # sent after it (like "#general • Today at 3:45 PM"), from the timestamp
    # set below, in each person's timezone.
    footer = f"#{msg.channel.name}"

    # Emojis look misaligned in titles, so use their :name:. Custom ones have
    # it, and normal ones (like ⭐) are looked up (or kept if it's not found).
    if emoji.id is not None:
        emoji_text = f":{emoji.name}:"
    else:
        emoji_text = demojize(emoji.name, language="alias")

    # Escape it, or Discord shows names like :heart: as the emoji itself
    emoji_text = discord.utils.escape_markdown(emoji_text).replace(":", "\\:")

    # Embed descriptions can have at most 4096 characters, while the text
    # with the link previews' descriptions added above can be longer
    content = shorten(content, 4096)

    # Make Embed with author as the author of message, and the title telling
    # what happened, with the board's emoji
    title = f"Deleted! {emoji_text}" if delete else f"Yoo! {emoji_text}"
    board_msg = create_embed(title=title, description=content,
                             footer=footer, author=msg.author)

    # Where the message is, to link to
    if delete:
        # The message before it, since it's being deleted (or the channel, if
        # there's none or it can't be got)
        try:
            previous = [prev async for prev in msg.channel.history(
                limit=1, before=msg
            )]
        except discord.HTTPException:
            previous = []
        if previous:
            jump_url = previous[0].jump_url
        else:
            jump_url = msg.channel.jump_url
        jump_label = "Jump to where it was"

    else:
        # The message itself, since it's still there
        jump_url = msg.jump_url
        jump_label = "Jump to message"

    # Give the link in the header, after the author's name, since footers
    # can't have links (and a header can have only one)
    board_msg.set_author(name=f"{msg.author.name} • {jump_label}",
                         url=jump_url, icon_url=msg.author.display_avatar.url)

    # When the message was sent
    board_msg.timestamp = msg.created_at

    # Our embed comes first, then the original ones. Discord allows at most
    # 6000 characters in all of them, so drop the last ones if too long.
    embeds = [board_msg] + original_embeds
    while len(embeds) > 1 and sum(len(embed) for embed in embeds) > 6000:
        embeds.pop()

    # Files to send, which must be under the server's upload limit
    files = []
    size_left = msg.guild.filesize_limit

    # The message's image, in our embed
    if image:
        board_msg.set_image(url=f"attachment://{board_file.filename}")
        files.append(board_file)
        size_left -= attachments[0].size

    # The images of the original embeds (copied, as they go with the message
    # when it's deleted)
    await copy_embed_images(embeds[1:], attachments_by_id, files, size_left)

    # Send embeds. This is done before deleting the message for deletboard,
    # so that the message isn't lost if sending fails.
    if files:
        embed_msg = await channel.send(files=files, embeds=embeds)
    else:
        embed_msg = await channel.send(embeds=embeds)

    # Delete the message for deletboard
    if delete:
        try:
            await msg.delete()
        except discord.NotFound:
            pass  # Someone else deleted it already
        except discord.HTTPException as error:
            # It's still there, so remove the post saying it's deleted, and
            # tell why it couldn't be deleted instead
            await embed_msg.delete()
            await send_cannot_delete(channel, msg, error)
            return

    # React so that more people can show their response (if I'm allowed to)
    try:
        await embed_msg.add_reaction(emoji)
    except discord.HTTPException:
        pass
# End of post_to_board()


# End of file
