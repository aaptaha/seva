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
DESCRIPTION_TAKE = """
Take specified amount of __available__ money from a user. \
You need to be an admin of the server to forcefully take money from others.

Usage: `/aa take @User#0001 50` (Takes ₹50 from user)

Cooldown: 10 seconds
"""


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.member)
@commands.command(
    name="take",
    description=DESCRIPTION_TAKE,
    brief="Admin takes money from you!",
    aliases=["लो", "લો", "ತೆಗೆದುಕೊ"]
)
@commands.has_permissions(administrator=True)
@commands.guild_only()
# Command definition starts
async def lenaa(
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
        fail = _("`Taking` implies another person, {fool}.").format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if member.bot:
        fail = _("Bots don't get to have money, {fool}!").format(fool=fool)
        fail += "\n" + _("Why are you on Discord?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if money is None or money <= 0:
        fail = (_("`Taking` implies something, {fool}.").format(fool=fool)
                + "\n" + _("How much money are you taking from the poor guy?"))
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Open database and get user's balance
    try:
        # Open the account if missing (like if they joined while I was off)
        await self.bot.open_bank_accounts(ctx.guild.id, member.id)

        check_cursor = await self.bot.execute_sql(
            "SELECT paise FROM bank WHERE user=?;", params=[member.id],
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
        fail = _("That guy is broke, {fool}. Doesn't have that much ₹₹₹.")
        fail = fail.format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    try:
        # Debit money
        await self.bot.execute_sql(
            "UPDATE bank SET paise=paise-? WHERE user=?;",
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

    if ctx.author == member:
        description = _("{member} successful vanished his money!")
        description = description.format(member=member.mention)
        taken = create_embed(title="😂", description=description)
        # No ctx because invoker's name is in description already

    else:
        description = _("₹{money} from {member} has been confiscated!")
        description = description.format(
            money=format_number(money / 100, ctx=ctx),
            member=member.mention
        )
        taken = create_embed(ctx, title="😱", description=description,
                             footer_action=_("Confiscated"))

    await ctx.send(embed=taken)
# End of lenaa()


# End of file
