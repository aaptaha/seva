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

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak
from Factory.ui import create_button, create_view

# Import helper function and validation strings
from .fetch_users import fetch_users
from .ban_validation_strings import ban_validation_str_dict


# Command decorators
@commands.command(
    name="ban",
    description=("Ban members using this command.\n\n"
                 "You can mention the users, or specify their "
                 "nicknames, usernames, or user IDs to ban them.\n\n"
                 "Usage:\n```\n"
                 "/aa ban <mentions/usernames/nicknames> <IDs> "
                 "<reason to ban>\n"
                 "```\nNote that if you want to specify IDs, for correct "
                 "parsing, they must be specified after any mentions or names "
                 "of users, and before the reason (which is a string).\n\n"
                 "Both Aaptaha and the user needs to have the `ban members` "
                 "permissions."),
    brief="Ban that shit now",
    aliases=["प्रतिबन्ध", "प्रतिबंध", "પ્રતિબન્ધ", "પ્રતિબંધ", "ನಿಷೇಧ"]
)
@commands.has_permissions(ban_members=True)
@commands.guild_only()
# Command definition starts
async def pratibandha(
    self, ctx: commands.Context,
    members: commands.Greedy[discord.Member],
    users: commands.Greedy[int],
    *, reason_embed: str = "No reason given."
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check for required permissions
    if not ctx.guild.me.guild_permissions.ban_members:
        fail = _("{fool} mod, give `ban members` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Converter converts member IDs to ints whenever possible
    # Thus, the IDs are either of people not in server, or guild not chunked,
    # or a part of reason str

    if users:  # Not an empty list
        users, reason_prepend, error = await fetch_users(self, ctx, users)

        # Numbers which aren't IDs are the start of the reason
        if reason_prepend and reason_embed == "No reason given.":
            reason_embed = reason_prepend
        elif reason_prepend:
            reason_embed = reason_prepend + " " + reason_embed

        if users:  # Not an empty list
            # Separate discord.Members and discord.Users, and append members to
            # the members list
            mems = [mem for mem in users if isinstance(mem, discord.Member)]
            members.extend(mems)
            users = [user for user in users if isinstance(user, discord.User)]

        # Return if error was spitted out and both lists are empty
        if not members and not users and error:
            return

    # Validate the arguments (check perms etc.) & get back sanitised data
    try:
        members, reason_embed, reason_audit = await self.validate(
            ctx, (await ban_validation_str_dict(ctx, fool)), members,
            reason_embed, raise_exception=(not users), fool=fool
        )
    except self.ValidationFailed:
        return
    else:
        if not users and not members:  # If both lists empty
            return

    ###########################################################################

    # Ask for deletion of messages, and/or to not DM the user, or to cancel
    # We will use buttons for interfacing.

    # We will first create the embved to send

    cleanup = [
        _("How many days worth of messages to delete?"),
        _("You can choose to") + " ",
        _("not notify members (press before day buttons), or") + " ",
        _("cancel the process of banning.") + " ",
        "__" + _("Use the buttons under 10 seconds.") + "__ ",
        _("The default is 0 days.")
    ]

    if not members:  # Members list empty
        # Then no need to give no DM option, since we anyways don't DM
        del cleanup[2]

    cleanup_embed = create_embed(title=f"**{cleanup[0]}**",
                                 description="".join(cleanup[1:]),
                                 thumbnail=asset_url(
                                     source=__file__,
                                     path="Assets/pre_ban.png"
                                 ))

    # Now we will construct the View

    buttons = []
    button_custom_ids = {}  # To store custom ids of buttons
    to_dm = True  # Whether to DM the users about them getting banned or not

    # Overriding default methods for our use case.
    # Specifically, the view should not close after pressing no-dm option,
    # and after 10 seconds the value should be 0 if no option selected.

    async def view_after_check(
        self: discord.ui.View,
        interaction: discord.Interaction
    ) -> None:
        """Override to not do anything, we will disable in button callback."""
        pass
    # End of view_after_check()

    async def button_callback(
        self: discord.ui.Button,
        interaction: discord.Interaction
    ) -> None:
        """Executed after someone presses a button."""

        if members and self.custom_id == button_custom_ids[8]:
            # `if members` => `members` list is not empty
            # See after button construction to know why index 8

            nonlocal to_dm
            to_dm = False
            self.disabled = True

            # Remove from embed about not dming, since option selected
            cleanup_embed.description = "".join(cleanup[1:2] + cleanup[3:])

            # Edit the msg with view
            await interaction.response.edit_message(
                content=_("Will not message the users about banning."),
                embed=cleanup_embed,
                view=self.view
            )
        else:
            await self.callback_default(interaction)
    # End of button_callback()

    # Now we will create buttons and then fill the button_custom_ids dict
    # 0-3 days on row 0, 4-7 days on row 1, no-dm and cancel on row 2

    buttons.append(create_button(label=_("0 days"), row=0,
                                 style=discord.ButtonStyle.success,
                                 callback=button_callback))

    # TRANSLATORS: Used the unicode separators to increase button length. You may not require using them if plural and singular string lengths are same.  # noqa: E501
    buttons.append(create_button(label=_("\u2009\u20091\u205fday\u2009\u2009"),
                                 row=0, style=discord.ButtonStyle.success,
                                 callback=button_callback))

    buttons.append(create_button(label=_("2 days"), row=0,
                                 style=discord.ButtonStyle.success,
                                 callback=button_callback))

    buttons.append(create_button(label=_("3 days"), row=0,
                                 style=discord.ButtonStyle.success,
                                 callback=button_callback))

    buttons.append(create_button(label=_("4 days"), row=1,
                                 style=discord.ButtonStyle.success,
                                 callback=button_callback))

    buttons.append(create_button(label=_("5 days"), row=1,
                                 style=discord.ButtonStyle.success,
                                 callback=button_callback))

    buttons.append(create_button(label=_("6 days"), row=1,
                                 style=discord.ButtonStyle.success,
                                 callback=button_callback))

    buttons.append(create_button(label=_("7 days"), row=1,
                                 style=discord.ButtonStyle.success,
                                 callback=button_callback))

    if members:  # Members list is not empty
        buttons.append(create_button(label=_("Don't msg them"),
                                     row=2, emoji="🤫",
                                     style=discord.ButtonStyle.primary,
                                     callback=button_callback))
    # else: Members list is empty
        # Then no need to give no DM option, since we anyways don't DM

    buttons.append(create_button(label=_("Cancel banning"), row=2, emoji="✖️",
                                 style=discord.ButtonStyle.danger,
                                 callback=button_callback))

    for index, button in enumerate(buttons):
        # Buttons are in order. Thus, indices 0-7 give buttons for 0-7 days,
        # 8 is for no-dm if it is there, 9 is for cancel
        button_custom_ids[index] = button.custom_id

    view = create_view(ctx, items=buttons, timeout=10,
                       after_check=view_after_check)

    view.message = await ctx.send(embed=cleanup_embed, view=view)
    await view.wait()
    try:
        await view.message.delete()
    except discord.NotFound:
        pass  # Message already deleted

    days = 0

    if view.value is not None:  # Otherwise the default value above

        if view.value.endswith(buttons[-1].custom_id):  # The cancel button
            no = _("Slow down on your trigger-happiness.\nNot banning.")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return

        # else:
        for key, value in button_custom_ids.items():
            if view.value.endswith(value):
                days = key

    ###########################################################################

    # Make the DM message to send on ban, unless told not to send it
    if to_dm:
        banned_dm = _("You have been banned from {guild} for:\n{reason}")
        banned_dm = banned_dm.format(guild=ctx.guild.name, reason=reason_embed)
        banned_dm = create_embed(description=banned_dm)

    user_names, user_ids = "", ""

    for member in members:
        # If human, send message before banning, to benefit from mutual server
        if to_dm and not member.bot:
            try:
                await member.send(embed=banned_dm)
            except discord.Forbidden:
                pass

        # Bannnn
        try:
            await member.ban(reason=reason_audit,
                             delete_message_seconds=(days * 86400))
        except discord.Forbidden:
            no = _("{fool}, why take away ban perm from me?")
            no = no.format(fool=fool.title())
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return
        except discord.HTTPException as e:
            no = _("Banning failed. Please report in the Meta server!")
            no += "\n```\n" + str(e) + "\n```"
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            raise
        else:
            # Populate member mention and id strings to send later
            user_names += str(member) + "\n"
            user_ids += format_number(member.id, ctx=ctx, commas=False) + "\n"

    # Ban users not in server
    for user in users:
        try:
            await ctx.guild.ban(user, reason=reason_audit,  # Bannnn
                                delete_message_seconds=(days * 86400))
        except discord.Forbidden:
            no = _("{fool}, why take away ban perm from me?")
            no = no.format(fool=fool.title())
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return
        except discord.HTTPException as e:
            no = _("Banning failed. Please report in the Meta server!")
            no += "\n```\n" + str(e) + "\n```"
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            raise
        else:
            user_names += str(user) + "\n"
            user_ids += format_number(user.id, ctx=ctx, commas=False) + "\n"

    user_names, user_ids = user_names.strip(), user_ids.strip()

    # Send confirmation

    if (len(members) + len(users)) == 1:
        days_worth = _("Days worth of messages deleted")
        if members:
            thumbnail = members[0].display_avatar.url
        else:
            thumbnail = users[0].display_avatar.url
        plural = False
    else:
        days_worth = _("Days worth of messages deleted for each")
        thumbnail = None
        plural = True

    gaya = create_embed(ctx, title=_("Banned successfully!"),
                        footer=("+🤫" if not to_dm else None),  # Append emoji
                        footer_action=_("Banned"), thumbnail=thumbnail,
                        image=asset_url(source=__file__,
                                        path="Assets/ban.gif"))

    # Max length of value of a field in an embed is 1024
    if len(user_names) > 1024 or len(user_ids) > 1024:
        # Since exceeded limit, we will put the info in embed description.
        # We will prefer usernames over IDs if possible.
        # Max length of embed description is 4096.
        header_user_str = "**" + _("Banned users:") + "**\n"
        header_id_str = "**" + _("Banned user IDs:") + "**\n"

        if len(user_names) <= 4096 - len(header_user_str):
            gaya.description = header_user_str + user_names
        elif len(user_ids) <= 4096 - len(header_id_str):
            gaya.description = header_id_str + user_ids
        else:
            gaya.description = _("Too many people banned!")
    else:
        gaya.add_field(name=(_("Users") if plural else _("User")),
                       value=user_names, inline=True)

        gaya.add_field(name=(_("IDs") if plural else _("ID")),
                       value=user_ids, inline=True)

    gaya.add_field(name=_("Reason"), value=reason_embed, inline=False)
    gaya.add_field(name=days_worth, value=format_number(days, ctx=ctx))

    await ctx.send(embed=gaya)
# End of pratibandha()


# End of file
