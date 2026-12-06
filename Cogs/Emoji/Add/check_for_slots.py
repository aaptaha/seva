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

# Import discord.py stuff
from discord.ext.commands import Context


def slot_available(ctx: Context, static_emoji: bool) -> bool:
    if static_emoji:
        no_of_emojis = len([i for i in ctx.guild.emojis if not i.animated])
    else:
        no_of_emojis = len([i for i in ctx.guild.emojis if i.animated])

    return no_of_emojis < ctx.guild.emoji_limit  # True if at least one slot
# End of slot_available()


# End of file
