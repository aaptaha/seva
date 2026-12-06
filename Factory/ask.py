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
from typing import Any, Optional, Union

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.translator import anuvaadak
from Factory.ui import create_button, create_view

# Import subclassed view class, for type hints
from Factory.View.view_class import Drishya


###############################################################################


# These ask the command's author with buttons, menus and pop-up forms, instead
# of waiting for them to reply with a message. Discord's policy forbids reading
# messages for commands, while buttons etc. work without reading messages.


###############################################################################


async def _answer(
    view: discord.ui.View,
    interaction: discord.Interaction,
    value: Any
) -> None:
    """Give the answer to the view waiting for it, and stop the view."""
    view.value = value
    await interaction.response.defer()
    view.stop()
# End of _answer()


async def _ask(
    ctx: Context,
    content: str,
    items: list[discord.ui.Item],
    *,
    timeout: float,
    timeout_content: str,
    after_check: Any = None
) -> Any:
    """
    Send content with items (like buttons or menus), and wait for the author
    to answer with them. The items must answer using _answer().

    Returns the answer, or None if there was no answer in time. In that case,
    the content is changed to timeout_content.
    """
    # Only the author can use the items (see create_view()).
    view = create_view(ctx, timeout=timeout, items=items,
                       after_check=after_check)
    view.message = await ctx.send(content, view=view)

    # Wait for an answer. wait() returns True if the view timed out.
    if await view.wait():
        view.disable_all_items()
        await view.message.edit(content=timeout_content, view=view)
        return None

    # Remove the question once answered, so that the channel stays clean.
    await view.message.delete()
    return view.value
# End of _ask()


async def _ask_select(
    ctx: Context,
    content: str,
    select: Union[discord.ui.RoleSelect, discord.ui.ChannelSelect,
                  discord.ui.UserSelect],
    *,
    timeout: float,
    timeout_content: str
) -> Optional[list]:
    """Ask with a select menu, and return the picked values."""
    # Answer with the picked values.
    async def callback(interaction: discord.Interaction) -> None:
        await _answer(select.view, interaction, select.values)

    select.callback = callback

    return await _ask(ctx, content, [select], timeout=timeout,
                      timeout_content=timeout_content)
# End of _ask_select()


###############################################################################


async def ask_role(
    ctx: Context,
    content: str,
    *,
    timeout: float,
    timeout_content: str
) -> Optional[discord.Role]:
    """Ask the author to pick a role. Returns None if not picked in time."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    select = discord.ui.RoleSelect(placeholder=_("Pick a role"))
    roles = await _ask_select(ctx, content, select, timeout=timeout,
                              timeout_content=timeout_content)

    return None if roles is None else roles[0]
# End of ask_role()


async def ask_channel(
    ctx: Context,
    content: str,
    *,
    timeout: float,
    timeout_content: str
) -> Optional[discord.TextChannel]:
    """Ask the author to pick a text channel. Returns None if not in time."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    select = discord.ui.ChannelSelect(placeholder=_("Pick a channel"),
                                      channel_types=[discord.ChannelType.text])
    channels = await _ask_select(ctx, content, select, timeout=timeout,
                                 timeout_content=timeout_content)

    # The menu gives partial channels, so get the full channel.
    return None if channels is None else ctx.guild.get_channel(channels[0].id)
# End of ask_channel()


async def ask_members(
    ctx: Context,
    content: str,
    *,
    timeout: float,
    timeout_content: str
) -> Optional[list[discord.Member]]:
    """Ask the author to pick members. Returns None if not picked in time."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Discord allows picking at most 25 in a menu.
    select = discord.ui.UserSelect(placeholder=_("Pick members"),
                                   max_values=25)

    return await _ask_select(ctx, content, select, timeout=timeout,
                             timeout_content=timeout_content)
# End of ask_members()


async def ask_yes_no(
    ctx: Context,
    content: str,
    *,
    timeout: float,
    timeout_content: str
) -> Optional[bool]:
    """Ask the author yes or no. Returns None if not answered in time."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Buttons which answer True or False.
    async def yes(
        button: discord.ui.Button,
        interaction: discord.Interaction
    ) -> None:
        await _answer(button.view, interaction, True)

    async def no(
        button: discord.ui.Button,
        interaction: discord.Interaction
    ) -> None:
        await _answer(button.view, interaction, False)

    items = [
        create_button(callback=yes, label=_("Yes"),
                      style=discord.ButtonStyle.success),
        create_button(callback=no, label=_("No"),
                      style=discord.ButtonStyle.danger),
    ]

    return await _ask(ctx, content, items, timeout=timeout,
                      timeout_content=timeout_content)
# End of ask_yes_no()


###############################################################################


class _TextForm(discord.ui.Modal):
    """A pop-up form with one text box, which answers the view asking it."""

    def __init__(
        self,
        asking_view: discord.ui.View,
        *,
        label: str,
        max_length: Optional[int],
        timeout: float
    ) -> None:
        super().__init__(title=label, timeout=timeout)

        # The view waiting for the text, and the text box.
        self.asking_view = asking_view
        self.text = discord.ui.TextInput(label=label, max_length=max_length)
        self.add_item(self.text)
    # End of __init__()

    async def on_submit(self, interaction: discord.Interaction) -> None:
        await _answer(self.asking_view, interaction, self.text.value)
    # End of on_submit()
# End of _TextForm class


async def ask_text(
    ctx: Context,
    content: str,
    *,
    label: str,
    timeout: float,
    timeout_content: str,
    max_length: Optional[int] = None
) -> Optional[str]:
    """
    Ask the author to type some text, in a pop-up form opened by a button.
    The label (at most 45 characters) is used for the button and the form.
    Returns None if the text wasn't given in time.
    """
    # The button opens the form.
    async def open_form(
        button: discord.ui.Button,
        interaction: discord.Interaction
    ) -> None:
        form = _TextForm(button.view, label=label, max_length=max_length,
                         timeout=timeout)
        await interaction.response.send_modal(form)

    # Keep the button usable after a click, in case the form gets closed.
    async def keep_enabled(
        view: Drishya,
        interaction: discord.Interaction
    ) -> None:
        pass

    button = create_button(callback=open_form, label=label,
                           style=discord.ButtonStyle.primary)

    return await _ask(ctx, content, [button], timeout=timeout,
                      timeout_content=timeout_content,
                      after_check=keep_enabled)
# End of ask_text()


###############################################################################


# End of file
