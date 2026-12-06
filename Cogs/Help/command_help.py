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
from inspect import Parameter

# Import discord.py stuff
from discord.ext.commands import Command, Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def send_command_help(self, ctx: Context, command: Command) -> None:
    _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

    title = _("Command: {command}").format(command=command.name)
    title = "**" + title + "**"

    help_str = command.description

    command_help = create_embed(ctx, title=title, description=help_str)

    if command.aliases:
        aliases = ", ".join(command.aliases)
        name = _("Aliases") if len(command.aliases) > 1 else _("Alias")
        name = "**" + name + "**"
        command_help.add_field(name=name, value=aliases, inline=False)

    # Commands taking text (the rest of the message) show this help if
    # `--help` is in the text, so tell how to keep it as text.
    if any(param.kind == Parameter.KEYWORD_ONLY
           for param in command.clean_params.values()):
        name = "**" + _("Note") + "**"
        note = _("--help shows help, put in quotes/codeblock for text")
        command_help.add_field(name=name, value=note, inline=False)

    await ctx.send(embed=command_help)
# End of send_command_help()


# End of file
