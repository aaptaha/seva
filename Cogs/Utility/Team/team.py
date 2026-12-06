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
from io import StringIO
from itertools import zip_longest
from random import shuffle
from typing import Optional

# Import external dependencies
from tabulate import tabulate

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.ask import ask_members, ask_yes_no
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.guild)
@commands.command(
    name="team",
    description=("Make groups/teams from a pool of members.\n\nUsage:\n"
                 "`/aa team <number of players in each team> [roles] "
                 "[users]`\n"
                 "\nUse the appropriate alias for the output nomenclature.\n\n"
                 "Cooldown: 10 seconds serverwide"),
    brief="Team up people randomly!",
    aliases=[
        "group", "दल", "टोली", "દળ", "ટોળી",
        "ತಣ್ಡ", "ತಂಡ", "ಗುಮ್ಪು", "ಗುಂಪು"
    ]
)
@commands.guild_only()
# Command definition starts
async def toli(
    self, ctx: commands.Context,
    number_of_players: Optional[int],
    roles: commands.Greedy[discord.Role] = None,
    members: commands.Greedy[discord.Member] = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    nomenclature = ctx.invoked_with

    if number_of_players is None:
        # TRANSLATORS: `team` here is the noun used for a team/group.
        fail = _("Specify at beginning how many players in {team}")
        fail = fail.format(team=nomenclature)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if number_of_players < 0:
        fail = _("negative number of players.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if number_of_players < 2:
        fail = _("{fool}, a `{team}` is made of two or more players.")
        fail = fail.format(fool=fool.title(), team=nomenclature)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if members is None and roles is None:
        fail = _("`{team}` is of members, {fool}. Mention roles/members.")
        fail = fail.format(team=nomenclature, fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if roles is not None:
        # First convert to list
        if members is None:
            members = []

        for role in roles:
            members.extend(role.members)

    # Ask if more members should be added, with buttons
    add_more = await ask_yes_no(
        ctx, _("Add more members? Waiting for 10s."), timeout=10,
        timeout_content=_("Alright, sorry for the delay.")
    )

    # If so, ask for them with a menu
    if add_more:
        more_members = await ask_members(
            ctx, _("Okay, please pick them in 60s."), timeout=60,
            timeout_content=_("Lol slomo, please prepare in advance. Thanks.")
        )

        if more_members is None:
            return

        members.extend(more_members)

    members = list(set(members))  # Convert to set to remove duplicates

    len_members = len(members)

    if len_members < 4:
        fail = _("Too low members to do fair division. Learn basic maths.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if len_members % number_of_players != 0:
        # TRANSLATORS: Consult the invoke cmd with dev for appropriate plural
        fail = _("Cannot divide {num_members} members into {teams}s "
                 "consisting of {num_players} members each.")
        fail = fail.format(num_members=len_members, teams=nomenclature,
                           num_players=number_of_players)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Number of players in each team
    number_of_teams = len_members // number_of_players

    shuffle(members)

    title = _("{team}ed up!").format(team=nomenclature.title())
    teams = create_embed(ctx, title=title)

    embed_limit_exceeded = False

    if number_of_teams > 25:
        embed_limit_exceeded = True
    else:
        for i in range(number_of_teams):
            start = i * number_of_players
            end = (i + 1) * number_of_players
            team = ", ".join(member.mention for member in members[start:end])
            if len(team) > 1024:
                embed_limit_exceeded = True
                break
            else:
                teams.add_field(
                    name=(
                        nomenclature + " #"
                        + format_number((i + 1), ctx=ctx, commas=False)
                    ),
                    value=team,
                    inline=False
                )

    if not embed_limit_exceeded:
        team_file = None
    else:  # Send the data in a file
        team_lists = []
        team_headers = []
        for i in range(number_of_teams):
            start = i * number_of_players
            end = (i + 1) * number_of_players
            team_lists.append([str(member) for member in members[start:end]])
            team_headers.append(f"{nomenclature.title()} {i+1}")

        # Transpose the list to construct columnar table
        team_lists = list(map(list, zip_longest(*team_lists, fillvalue="")))

        team_file = discord.File(
            StringIO(tabulate(
                team_lists, headers=team_headers, tablefmt="psql")
            ),
            filename=f"{nomenclature}s.txt"
        )

    await ctx.send(embed=teams, file=team_file)
# End of toli()


# End of file
