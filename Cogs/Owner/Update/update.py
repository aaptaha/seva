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
import asyncio
from pathlib import Path

# Import discord.py stuff
from discord.ext import commands

# We need to clear translation cache if only that repo gets updated
from Factory.translator import anuvaadak_safai


async def update_git(repo_path: Path, *, show_stderr: bool = False) -> None:
    """
    Run git pull inside the provide git repo if the working tree is clean.

    Raises RuntimeError on any failure.
    Raise ValueError if the repo is already up-to-date.

    Raised errors contain the error string to show to the user.
    """

    err_str = "This should NOT have happened. Please investigate ASAP."

    # -------------------------------------------------------------------------

    status_cmd = await asyncio.create_subprocess_exec(
        "git", "status", "--porcelain",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=repo_path
    )
    stdout, stderr = await status_cmd.communicate()

    if status_cmd.returncode != 0:
        raise RuntimeError(f"`git status --porcelain` failed. {err_str}")

    if stdout:
        raise RuntimeError(f"Tree is dirty. {err_str}")

    # -------------------------------------------------------------------------

    rev_parse_cmd = await asyncio.create_subprocess_exec(
        "git", "rev-parse", "HEAD",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=repo_path
    )
    stdout, stderr = await rev_parse_cmd.communicate()

    if rev_parse_cmd.returncode != 0:
        raise RuntimeError("`git rev-parse HEAD` failed before pull. "
                           + err_str)

    head_ref = stdout.decode().strip()  # Without the newline at the end

    # -------------------------------------------------------------------------

    # Only fast-forward, so that a diverged or unrelated history (like after
    # moving to a new repo) fails instead of being merged or rebased, whatever
    # the pull.rebase config is.
    pull_cmd = await asyncio.create_subprocess_exec(
        "git", "pull", "--ff-only",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=repo_path
    )
    stdout, stderr = await pull_cmd.communicate()

    if pull_cmd.returncode != 0:
        raise_str = f"Pull failed. {err_str}"
        if show_stderr:
            raise_str += "\nstderr:\n```\n" + stderr.decode() + "\n```"

        reset_cmd = await asyncio.create_subprocess_exec(
            "git", "reset", "--hard", head_ref,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=repo_path
        )
        stdout, stderr = await reset_cmd.communicate()

        if reset_cmd.returncode != 0:
            raise_str += "\nBruhhh even the reset command failed!"

        raise RuntimeError(raise_str)

    if stdout.decode().strip() == "Already up to date.":
        raise ValueError("Already up to date.")
# End of update_git()


# Command decorators
@commands.command(description="Update bot")
# Command definition starts
async def naveentam(
    self,
    ctx: commands.Context,
    show_stderr: bool = False
) -> None:

    # Get the cwd - the path of the main script, not this file.
    main_repo = Path().resolve()

    # The translation repo.
    translation_repo = (main_repo / "Anuvaada").resolve()

    await ctx.send("Updating anuvaada repo...")
    try:
        await update_git(translation_repo, show_stderr=show_stderr)
    except RuntimeError as e:
        await ctx.send(str(e))
        return
    except ValueError as e:
        await ctx.send(str(e))
    else:
        await ctx.send("Repo updated, clearing translation cache.")
        anuvaadak_safai()

    await ctx.send("Updating bot repo...")
    try:
        await update_git(main_repo, show_stderr=show_stderr)
    except RuntimeError as e:
        await ctx.send(str(e))
        return
    except ValueError as e:
        await ctx.send(str(e))
    else:
        await ctx.send("Repo updated, restarting.")
        restart_cmd = self.bot.get_command("on_off")
        await restart_cmd(ctx)
# End of naveentam()


# End of file
