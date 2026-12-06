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
import inspect
import types
from typing import Callable, Optional

# Import discord.py stuff
from discord import Interaction, HTTPException
from discord.ui import View


class Drishya(View):
    """
    Subclass of discord.ui.View to allow rapid creation of views in commands.
    """
    def __init__(
        self,
        interaction_check: Optional[Callable[[View, Interaction], bool]],
        after_check: Optional[Callable[[View, Interaction], None]],
        on_timeout: Optional[Callable[[View], None]],
        /, *args, **kwargs
    ) -> None:
        """
        interaction_check() coroutine must be of the following signature:
            - interaction_check(self, interaction: discord.Interaction) -> bool
            - interaction_check(view: discord.ui.View,
                                interaction: discord.Interaction) -> bool

        In case no function provided, it defaults to returning True.

        after_check() is a function which is executed if an interaction_check
        returns True. Useful for doing some preprocessing before control is
        passed to the Item's callback. For eg., disabling all Items.

        Coroutine's signature must be either (where self is View object):
            - after_check(self, interaction: discord.Interaction) -> None
            - after_check(view: discord.ui.View,
                          interaction: discord.Interaction) -> None

        In case no function provided, it defaults to disabling all the Items.

        on_timeout() executes after a timeout has elapsed. The default
        behaviour is to disable all items in the view, and if self.message is
        set, edit the message to reflect the disabled item view.
        Signature: on_timeout(self) -> None (or a discord.ui.View arg as above)

        For rest, pass the arguments just like you would to discord.ui.View.
        """
        super().__init__(*args, **kwargs)
        self.value = None
        self.message = None
        self.set_custom_interaction_check(interaction_check)
        self.set_after_check(after_check)
        self.set_on_timeout(on_timeout)
    # End of __init__()

    def disable_all_items(self) -> None:
        for item in self.children:
            item.disabled = True
    # End of disable_all_items()

    async def custom_interaction_check(self, interaction: Interaction) -> bool:
        return True
    # End of custom_interaction_check()

    async def after_check(self, interaction: Interaction) -> None:
        self.disable_all_items()
    # End of custom_interaction_check()

    async def on_timeout_default(self) -> None:
        """
        Default on_timeout().
        Made a separate function so as to allow using this in custom functions.
        """
        self.disable_all_items()
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except HTTPException:
                pass  # Maybe the message is deleted?
            except Exception:
                raise
    # End of on_timeout_default()

    async def on_timeout(self) -> None:
        await self.on_timeout_default()
    # End of on_timeout()

    def set_custom_interaction_check(
        self,
        interaction_check: Optional[Callable[[View, Interaction], bool]]
    ) -> None:
        if interaction_check is None:
            return  # Don't touch the default

        if not inspect.iscoroutinefunction(interaction_check):
            raise TypeError("interaction_check of View must be a coroutine.")

        signature = inspect.signature(interaction_check)
        parameters = list(signature.parameters.items())

        if (
            len(parameters) != 2
            or signature.return_annotation != bool
            or not (
                issubclass(parameters[0][1].annotation, View)
                or (  # Either annotated, or self with no typehint
                    parameters[0][0] == "self"
                    and issubclass(parameters[0][1].annotation, inspect._empty)
                )
            )
            or not issubclass(parameters[1][1].annotation, Interaction)
        ):
            raise TypeError("Bad signature for View's interaction_check.")

        self.custom_interaction_check = types.MethodType(interaction_check,
                                                         self)
    # End of set_interaction_check()

    def set_after_check(
        self,
        after_check: Optional[Callable[[View, Interaction], None]]
    ) -> None:
        if after_check is None:
            return  # Don't touch the default

        if not inspect.iscoroutinefunction(after_check):
            raise TypeError("after_check of custom View must be a coroutine.")

        signature = inspect.signature(after_check)
        parameters = list(signature.parameters.items())

        if (
            len(parameters) != 2
            or signature.return_annotation is not None
            or not (
                issubclass(parameters[0][1].annotation, View)
                or (  # Either annotated, or self with no typehint
                    parameters[0][0] == "self"
                    and issubclass(parameters[0][1].annotation, inspect._empty)
                )
            )
            or not issubclass(parameters[1][1].annotation, Interaction)
        ):
            raise TypeError("Bad signature for custom View's after_check.")

        self.after_check = types.MethodType(after_check, self)
    # End of set_after_check()

    def set_on_timeout(
        self,
        on_timeout: Optional[Callable[[View], None]]
    ) -> None:
        if on_timeout is None:
            return  # Don't touch the default

        if not inspect.iscoroutinefunction(on_timeout):
            raise TypeError("on_timeout of custom View must be a coroutine.")

        signature = inspect.signature(on_timeout)
        parameters = list(signature.parameters.items())

        if (
            len(parameters) != 1
            or signature.return_annotation is not None
            or not (
                issubclass(parameters[0][1].annotation, View)
                or (  # Either annotated, or self with no typehint
                    parameters[0][0] == "self"
                    and issubclass(parameters[0][1].annotation, inspect._empty)
                )
            )
        ):
            raise TypeError("Bad signature for custom View's on_timeout.")

        self.on_timeout = types.MethodType(on_timeout, self)
    # End of set_on_timeout()

    async def interaction_check(self, interaction: Interaction) -> bool:
        if (await self.custom_interaction_check(interaction)):
            await self.after_check(interaction)
            return True
        else:
            return False
    # End of interaction_check()
# End of View class


# End of file
