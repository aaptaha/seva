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

# Import standard library dependencies
from typing import Union

# Import external dependencies
import aiosqlite

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.member)
@commands.command(
    name="₹",
    description=("Check how much money you have.\n\nUsage: `/aa ₹`\n\n"
                 "Cooldown: 10 seconds"),
    brief="Check how much money you have!",
    aliases=[
        "paisa", "bal", "balance", "पैसा", "राशि", "પૈસા", "રાશિ",
        "ಹಣ", "ದುಡ್ಡು"
    ]
)
@commands.guild_only()
# Command definition starts
async def paisaa(
    self, ctx: commands.Context,
    *, member: Union[discord.Member, str] = None
) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check if the optional mention/name is there, or else give OP's balance
    if member is None:  # If no mention is there
        member = ctx.author
    elif isinstance(member, str):  # If only user#1234 is there but no mention
        member = ctx.guild.get_member_named(member)
        if member is None:
            fail = (_("No member found for the given name.") + "\n"
                    + _("Note that names are case-sensitive."))
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
            return

    if member.bot:
        fail = _("{fool}, bots don't get to have money!")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Open database and execute query
    try:
        # Open the account if missing (like if they joined while I was off)
        await self.bot.open_bank_accounts(ctx.guild.id, member.id)

        cursor = await self.bot.execute_sql(
            "SELECT paise FROM bank WHERE user=?;", params=[member.id],
            guild_id=ctx.guild.id, cursor=True
        )
    except aiosqlite.Error:
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=self.db_error(ctx)))
        return
    else:
        # fetchall() returns list of tuples; Here it's like [(12300,)]
        amount_in_bank = (await cursor.fetchall())[0][0]
        money = format_number(amount_in_bank / 100, ctx=ctx)
        await cursor.close()

    if member == ctx.author:
        # TRANSLATORS: Example usage of this is -> You have ₹100.
        description = _("You have ₹{money}.").format(money=money)
    else:
        description = _("{member} has ₹{money}.").format(member=member.mention,
                                                         money=money)

    if amount_in_bank == 0:
        description += "\n" + _("||You're broke... Did you get your daily?||")
    else:
        description += "\n" + _("||Of course bruh, for use only in bot.||")

    bank = _("{guild_name} Payments Bank\\™").format(guild_name=ctx.guild.name)

    # create_embed has been modified to account for non-ASCII ₹
    bal_embed = create_embed(ctx, title=bank, description=description,
                             thumbnail=asset_url(source=__file__,
                                                 path="Assets/sonu.png"))

    await ctx.send(embed=bal_embed)
# End of paisaa()


# End of file
