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
import pickle
from typing import Optional

# Import external dependencies
import aiofiles
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.ask import ask_yes_no
from Factory.embed import create_embed
from Factory.translator import anuvaadak


DESCRIPTION_WC = """
Set welcome message to be sent in a channel when a user joins the server.

You have to specify the channel where the message would be sent.
While this is meant to be used as a welcome message, you can use this to log \
member joins.

The message is sent in the form of an embed, hence this command works in the \
same way as the `say` command. Refer to the `say` command's help to learn \
the usage.

For example:
/aa welcome #entrance --title Ooooh! --image https://some_image_link

Make sure the image and/or thumbnail URLs are always valid, i.e., not deleted \
or removed, as that will cause the embed to not have them. Uploads are \
currently not supported.

You can specify the server name with {server}, and mention user with {user}.
On use of {user}, there will also be a normal ping outside the embed, as embed
won't ping the user, and also sometimes doesn't show user properly.

The embed will be sent once for confirmation.

To turn off welcome messages, use /aa welcome off

You need manage server and manage messages permissions.
Aaptaha needs send messages & embed links permissions in the provided channel.

Cooldown: 30 seconds serverwide
"""


# Command decorators
@commands.cooldown(1, 30, commands.BucketType.guild)
@commands.command(
    name="welcome",
    description=DESCRIPTION_WC,
    brief="Set welcome message on user join",
    aliases=["स्वागत", "સ્વાગત", "ಸ್ವಾಗತ"]
)
@commands.has_permissions(manage_guild=True, manage_messages=True)
@commands.guild_only()
# Command definition starts
async def swaagat_karo(
    self, ctx: commands.Context,
    channel: Optional[discord.TextChannel],
    *, message: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Path for file
    path = f"./Dattaamshanidhi/{ctx.guild.id}/welcome.pickle"

    if channel is None:
        if message != "off":
            fail = _("Where to `welcome` users, dimwit?")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
        else:
            if await asyncos.path.isfile(path):
                await asyncos.remove(path)
                await ctx.send(_("Okay, I will no longer send welcome "
                                 "messages."))
            else:
                fail = _("It's already off, dimwit.")
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=fail))
        return  # We return in any case

    if message is None:
        fail = _("Can't send nothing as welcome message!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if ctx.message.attachments:
        fail = _("Uploads not supported, use URLs.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    perms = channel.permissions_for(ctx.guild.me)

    if not perms.send_messages:
        fail = _("Dimwit mod, I need `send messages` permission in that "
                 "channel!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if not perms.embed_links:
        fail = _("Dimwit mod, I need `embed links` permission in that "
                 "channel!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if not perms.attach_files:
        fail = _("Dimwit mod, I need `attach files` permission in that "
                 "channel!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Use the say command to send the embed (and temporarily substitute)

    server_name_replace = "{" + ctx.guild.name + "}"
    member_mention_replace = "{" + ctx.author.mention + "}"

    test_msg = message.replace("{server}", server_name_replace)
    test_msg = test_msg.replace("{user}", member_mention_replace)
    say_command = self.bot.get_command("say")
    welcome_embed = await say_command(ctx, text=test_msg, return_embed=True)

    if welcome_embed is None or not isinstance(welcome_embed, discord.Embed):
        fail = _("Error parsing. Test with `/aa say` first.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return
    else:
        # Substitute back the placeholders
        def substitute_back(embed_str: Optional[str]) -> Optional[str]:
            if isinstance(embed_str, str):  # Can be None too
                embed_str = embed_str.replace(server_name_replace, "{server}")
                embed_str = embed_str.replace(member_mention_replace, "{user}")
            return embed_str

        welcome_embed.title = substitute_back(welcome_embed.title)
        welcome_embed.description = substitute_back(welcome_embed.description)

    not_setting = _("Okay, not setting welcome message. "
                    "Test embeds with `/aa say`.")

    # Ask if the embed is fine, with buttons
    acceptable = await ask_yes_no(
        ctx,
        _("Is the embed above fine? Press No on errors. 20s."),
        timeout=20,
        timeout_content=not_setting
    )

    # None if timed out, which already told the user above
    if acceptable is None:
        return

    if not acceptable:
        await ctx.send(not_setting)
        return

    # Store the settings

    welcome_dict = {
        "channel_id": channel.id,
        "embed": welcome_embed
    }

    async with aiofiles.open(path, "wb") as f:
        pickled_settings = pickle.dumps(welcome_dict)
        await f.write(pickled_settings)

    await ctx.send(_("Done!"))
# End of swaagat_karo()


# End of file
