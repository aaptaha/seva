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
from discord import Interaction
from discord.ui import Select


class Soochi(Select):
    """
    Subclass of discord.ui.Select to aid in rapid creation of views.
    सूची == List (Here, dropdown) :)
    """
    def __init__(
        self,
        callback: Optional[Callable[[Select, Interaction], None]],
        /, *args, **kwargs
    ) -> None:
        """
        callback coroutine must be of the following signature:
            callback(self, interaction: discord.Interaction) -> None

        In case no function provided, the default callback updates the view
        by disabling all items, stopping the view after setting
        view.value = list of labels of the options selected by the user.

        For rest, pass the arguments just like you would to discord.ui.Select.
        """
        super().__init__(*args, **kwargs)
        self.set_callback(callback)
    # End of __init__()

    async def callback(self, interaction: Interaction) -> None:
        self.view.value = self.values
        await interaction.response.edit_message(view=self.view)
        self.view.stop()
    # End of callback()

    def set_callback(
        self,
        callback: Optional[Callable[[Select, Interaction], None]]
    ) -> None:
        if callback is None:
            return

        if not inspect.iscoroutinefunction(callback):
            raise TypeError("callback of Select must be a coroutine.")

        signature = inspect.signature(callback)
        parameters = list(signature.parameters.items())

        if (
            len(parameters) != 2
            or signature.return_annotation is not None
            or not (
                issubclass(parameters[0][1].annotation, Select)
                or (  # Either annotated, or self with no typehint
                    parameters[0][0] == "self"
                    and issubclass(parameters[0][1].annotation, inspect._empty)
                )
            )
            or not issubclass(parameters[1][1].annotation, Interaction)
        ):
            raise TypeError("Bad signature for Select's callback.")

        self.callback = types.MethodType(callback, self)
    # End of set_callback()
# End of Soochi class


# End of file
