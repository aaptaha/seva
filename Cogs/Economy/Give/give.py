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
from typing import Optional

# Import external dependencies
import aiosqlite

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.numbers import format_number, to_paise
from Factory.translator import anuvaadak


# Define strings to use later
DESCRIPTION_GIVE = """
Give specified amount of __available__ money to another user.

Usage: `/aa give @User#0001 50` (Gives ₹50 to user)

Cooldown: 10 seconds
"""


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.member)
@commands.command(
    name="give",
    description=DESCRIPTION_GIVE,
    brief="Give money to others",
    aliases=["दो", "આપો", "ಕೊಡು"]
)
@commands.guild_only()
# Command definition starts
async def denaa(
    self, ctx: commands.Context,
    member: Optional[discord.Member],
    money: Optional[float]
) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Convert money to paise
    money = to_paise(money)

    # Check for valid arguments

    if member is None:
        fail = _("`Giving` implies another person, {fool}.").format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if member == ctx.author:
        fail = (_("😂 This is useless. Increase your IQ!") + "\n"
                + "https://u.nu/essential-thing-for-increasing-iq")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if member.bot:
        fail = _("Bots don't get to have money, {fool}!").format(fool=fool)
        fail += "\n" + _("Why are you on Discord?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if money is None or money <= 0:
        fail = (_("`Giving` implies something, {fool}.").format(fool=fool)
                + "\n" + _("How much money are you giving?"))
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Open database and get user's balance
    try:
        # Open the accounts if there're none (like if they joined while I was
        # offline), else the money given would vanish
        await self.bot.open_bank_accounts(ctx.guild.id, ctx.author.id,
                                          member.id)

        check_cursor = await self.bot.execute_sql(
            "SELECT paise FROM bank WHERE user=?;", params=[ctx.author.id],
            guild_id=ctx.guild.id, cursor=True
        )
    except aiosqlite.Error:
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=self.db_error(ctx)))
        return
    else:
        row = (await check_cursor.fetchall())[0][0]
        await check_cursor.close()

    # Check if user has the required amount
    if row < money:
        formatted_wallet = format_number(row / 100, ctx=ctx)
        fail = (_("You are broke, {fool}.").format(fool=fool) + "\n"
                + _("You only have ₹{money}.").format(money=formatted_wallet))
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    try:
        # Debit money
        await self.bot.execute_sql(
            "UPDATE bank SET paise=paise-? WHERE user=?;",
            params=(money, ctx.author.id), guild_id=ctx.guild.id
        )

        # Credit money
        await self.bot.execute_sql(
            "UPDATE bank SET paise=paise+? WHERE user=?;",
            params=(money, member.id), guild_id=ctx.guild.id
        )
    except aiosqlite.OperationalError:
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=self.db_error(ctx)))
        return
    else:
        # Commit the transaction and close database connection
        await self.bot.commit_sql_transaction(ctx.guild.id)

    # Send confirmation

    title = _("Transaction successful!")
    description = _("{author} gave ₹{money} to {member}!").format(
                      author=ctx.author.name, member=member.name,
                      money=format_number(money / 100, ctx=ctx)
                  )

    # Didn't pass context here since author's name already in message
    await ctx.send(embed=create_embed(title=title, description=description))
# End of denaa()


# End of file
