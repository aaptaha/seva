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
from inspect import cleandoc
import re
from runpy import run_module
from typing import Optional

# Import external dependencies
import aiofiles
import pendulum

# Import discord.py stuff
from discord.ext import commands


# Command decorators
@commands.command(description="Execute python code")
# Command definition starts
async def chalao(
    self, ctx: commands.Context,
    tabs: Optional[bool] = False,
    *, code: str = None
) -> None:
    if code is None:
        await ctx.send("Kya chalana hai bhrata?")
        return

    # Remove formatting from code, if any
    code = code.strip("```")
    code = code.strip("``")
    code = code.strip("`")

    # If the markdown formatting specified the language, remove it
    if code[:6] == "python":
        code = code[6:]

    # Split code based on newlines, but don't split if \n in a string
    # From https://stackoverflow.com/a/24037341
    # The regex is modified to account for single quotes as well
    line_matcher = re.compile(r"""(?:"[^"]*"|'[^']*'|.)+|(?!\Z)""")

    # Get the code in split lines
    code = line_matcher.findall(code)

    # Set the character which is used in indenting the code
    indent = "\t" if tabs else "    "

    # Blacklisted words to avoid dangerous code execution
    blacklist = ("os", "exec", "shell", "subprocess", "sys", "eval", "pickle")

    # Set filename
    filename = "chalao_" + str(pendulum.now()).replace(".", "_") + ".py"

    # Print code to a file which will be imported later
    # Use Dattaamshanidhi so that files that change are located at one place
    async with aiofiles.open(f"./Dattaamshanidhi/Owner/{filename}", "w") as f:

        # Add the info of person who requested to run (which would be owner)
        # This is for logging purposes.
        await f.write(f"# Ran by: {ctx.author} ({ctx.author.id})\n"
                      f"# On {pendulum.now()}\n"
                      f"# Via {ctx.invoked_with} command\n"
                      f"# From {'DMs' if ctx.guild is None else ctx.guild} "
                      f"{ctx.guild.id if ctx.guild is not None else ''}\n\n\n")

        # Add the function definition's start
        # This function will be called later to execute the code
        await f.write("async def execute_code(self, ctx):\n"
                      f"{indent}try:\n")  # Try block to catch errors

        # Now write to file the supplied code
        for line in code:
            if not any(word in line for word in blacklist):
                # Double-indent due to being in try block.
                await f.write(f"{indent}{indent}{line.rstrip()}\n")

        # Catch exceptions
        await f.write(f"\n{indent}except Exception as e:\n"
                      f"{indent}{indent}err = f'In the code,\\n"
                      "```\\n{e.__class__.__name__}\\n{e}\\n```'\n"
                      f"{indent}{indent}await ctx.send(err)\n\n")

        # Indicate the code has been executed completely if no exceptions
        await f.write(f"{indent}else:"
                      "await ctx.send('```Completed!```')\n\n")

        # Write the caller from main
        await f.write(cleandoc("""
            if __name__ == '__main__':
                import asyncio
                task = asyncio.create_task(execute_code(self, ctx))
            """) + "\n")

        await f.flush()

    # Now execute the code, and send the error or confirmation
    try:
        # Import the module / file
        run_module(f"Dattaamshanidhi.Owner.{filename[:-3]}",
                   init_globals={"self": self, "ctx": ctx},
                   run_name="__main__")
    except Exception as e:
        await ctx.send(f"```{e.__class__.__name__}\n{e}```")
    else:
        await ctx.send("```Chala diya :)```")   # This will be sent first
# End of chalao()


# End of file
