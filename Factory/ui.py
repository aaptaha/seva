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
from typing import Any, Callable, Union
from random import getrandbits

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import translator
from Factory.translator import anuvaadak

# Import subclassed classes with overriden methods
from .View.view_class import Drishya
from .Button.button_class import Gandda
from .Select.select_class import Soochi


def create_view(
    ctx: Context = None,
    *,
    timeout: float = 180.0,
    message: discord.Message = None,
    interaction_check: Callable[[Any, discord.Interaction], bool] = None,
    allowed_user_ids: set[int] = None,
    after_check: Callable[[Any, discord.Interaction], None] = None,
    on_timeout: Callable[[Any], None] = None,
    items: list[Union[Gandda, Soochi]] = None
) -> Drishya:
    """
    This function creates a View.

    You can supply a message and it will create a view based on components.

    Or you can give a list of Items, and it will add them to view and return.
    Only created from factory functions create_button() and create_select()
    are supported, avoid sending otherwise.

    After timeout seconds, the view will stop, and if on_timeout is not
    supplied, the default behaviour is to disabled all items in the view,
    and if view.message is set, it will edit that message to reflect it.

    If no interaction_check is provided and ctx is provided, it will make a
    check so that only only ctx.author interacts and will send ephemeral fail
    message.

    If no interaction_check and no ctx is provided, it will return True always.

    If no after_check is provided, it will disable all the items in the view
    by default.

    For more on the function types, see __init__'s docstring of Drishya class.
    """
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Convert message components to view if message is supplied.
    if message is not None:
        return Drishya.from_message(message, timeout=timeout)

    if ctx is not None and interaction_check is None:
        async def interaction_check(
            view: Drishya,
            interaction: discord.Interaction
        ) -> bool:
            if interaction.user.id in interaction_check.allowed_user_ids:
                return True
            else:
                await interaction.response.send_message(_("Msg is not yours."),
                                                        ephemeral=True)
                return False
        # End of interaction_check

        # For use in the above function
        if allowed_user_ids is None:
            interaction_check.allowed_user_ids = set([ctx.author.id])
        else:
            interaction_check.allowed_user_ids = allowed_user_ids

    view = Drishya(interaction_check, after_check, on_timeout, timeout=timeout)

    if items is not None:
        for item in items:  # Add items to view
            view.add_item(item)

        for item in items:  # Update items
            item._view = view

    return view
# End of create_view()


def create_button(
    *,
    callback: Callable[[Any, discord.Interaction], bool] = None,
    label: str = None,
    style: discord.ButtonStyle = discord.ButtonStyle.grey,
    custom_id: str = None,
    disabled: bool = False,
    url: str = None,
    emoji: Union[discord.PartialEmoji, discord.Emoji, str] = None,
    row: int = None
) -> Gandda:
    """
    Create a subclassed discord.ui.Button with a custom callback.
    If no custom_id & URL given, a random 50 bit numeric ID will be generated.
    """
    if custom_id is not None and url is not None:
        raise ValueError("Buttons with URL cannot have a custom ID.")

    if custom_id is None and url is None:
        custom_id = str(getrandbits(50))

    return Gandda(callback, label=label, style=style, custom_id=custom_id,
                  disabled=disabled, url=url, emoji=emoji, row=row)
# End of create_button()


def create_select(
    *,
    callback: Callable[[Any, discord.Interaction], bool] = None,
    custom_id: str = None,
    options: list[discord.SelectOption] = None,
    placeholder: str = None,
    min_values: int = 1,
    max_values: int = 1,
    disabled: bool = False,
    row: int = None
) -> Soochi:
    """
    Create a subclassed discord.ui.Select with a custom callback.
    If no custom_id provided, a random 50 bit numeric ID will be generated.
    """
    if custom_id is None:
        custom_id = str(getrandbits(50))

    kwarg_dict = {"placeholder": placeholder, "disabled": disabled, "row": row,
                  "min_values": min_values, "max_values": max_values,
                  "custom_id": custom_id}

    if options is not None:
        kwarg_dict["options"] = options

    return Soochi(callback, **kwarg_dict)
# End of create_select()


# End of file
