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
import asyncio
import random
from typing import Optional

# Import external dependencies
import aiosqlite

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.numbers import format_number, to_paise
from Factory.translator import anuvaadak

# Define strings to use later

DESCRIPTION_BF = """
This command lets you bet money on toss. If you win you earn some money.

Here are some ways to bet ₹5 on heads: ```
/aa betflip 5 heads
/aa betflip 5 head
/aa bf 5 h
/aa सिक्का 5 चित्त
/आ सिउ 5 चित्त
/આ સિઉ 5 છાપ
/ಆ ನಾಣ್ಯ 5 ತಲೆ
```
For heads use `heads`, `head`, `h`, `चित्त`, `છાપ`, or `ತಲೆ`.
For tails use `tails`, `tail`, `t`, `पट्ट`, `કાંટો`, or `ಬಾಲ`.

Of course, the fastest way is to use short forms.

Cooldown: 15 seconds
"""


# Command decorators
@commands.cooldown(1, 15, commands.BucketType.member)
@commands.command(
    name="betflip",
    description=DESCRIPTION_BF,
    brief="Bet money on toss",
    aliases=["bf", "सिक्का", "सिउ", "સિક્કો", "સિઉ", "ನಾಣ್ಯ"]
)
@commands.guild_only()
# Command definition starts
async def sikkaa(
    self, ctx: commands.Context,
    amount: Optional[float],
    choice: Optional[str]
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Convert amount to paise
    amount = to_paise(amount)

    # Check for valid arguments

    if amount is None or amount <= 0:
        fail = _("Please bet some money.\nAin't getting free money, {fool}.")
        fail = fail.format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if choice in ("heads", "head", "h", "चित्त", "છાપ", "ತಲೆ"):
        choice = _("heads")
    elif choice in ("tails", "tail", "t", "पट्ट", "કાંટો", "કાઁટો", "ಬಾಲ"):
        choice = _("tails")
    else:  # Comes here even if None
        fail = _("You're tossing a coin. Specify heads/tails, {fool}.")
        fail = fail.format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Open database and get user's balance
    try:
        # Open the account if missing (like if they joined while I was off)
        await self.bot.open_bank_accounts(ctx.guild.id, ctx.author.id)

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
    if row < amount:
        formatted_wallet = format_number(row / 100, ctx=ctx)
        fail = (_("You are broke, {fool}.").format(fool=fool) + "\n"
                + _("You only have ₹{money}.").format(money=formatted_wallet))
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Debit money
    await self.bot.execute_sql(
        "UPDATE bank SET paise=paise-? WHERE user=?;",
        params=(amount, ctx.author.id), guild_id=ctx.guild.id
    )

    # Viru sikka uchaal
    toss_embed = create_embed(ctx, title=_("Tossing"),
                              footer_action=_("Tossed"),
                              image=asset_url(source=__file__,
                                              path="Assets/toss.gif"))
    toss = await ctx.send(embed=toss_embed)

    # ctx.author is watching the gif
    await asyncio.sleep(11.22)

    result, filename = random.choice((
        (_("heads"), "heads.png"),
        (_("tails"), "tails.png")
    ))

    # Now determine if bet was successful
    if result == choice:

        # Amount won (in paise)
        if amount <= 5_00:
            won = amount * 2
        elif amount <= 50_00:
            won = int(amount * 1.5)
        elif amount <= 2000_00:
            won = int(amount * 1.25)
        elif amount <= 5000_00:
            won = int(amount * 1.15)
        else:
            won = int(amount * 1.01)

        # Credit money
        await self.bot.execute_sql(
            "UPDATE bank SET paise=paise+? WHERE user=?;",
            params=(won, ctx.author.id), guild_id=ctx.guild.id
        )

        # Send khush-khabari
        toss_embed.title = _("Congratulations!")
        toss_embed.description = _("It's a {result}!") + "\n"
        toss_embed.description += _("You bet ₹{amount} and won ₹{won}!")
        toss_embed.description = toss_embed.description.format(
            result=result,
            amount=format_number(amount / 100, ctx=ctx),
            won=format_number(won / 100, ctx=ctx)
        )
        # End of satisying winning condition

    else:  # Lost bet, send condolences
        # Send afsos
        toss_embed.title = _("Ouch!")
        toss_embed.description = _("It's a {result}!") + "\n"
        toss_embed.description += _("Told you gambling is bad.")
        toss_embed.description = toss_embed.description.format(result=result)

    # Send the embed indicating the result
    toss_embed.set_image(url=asset_url(source=__file__,
                                       path="Assets/" + filename))
    await toss.edit(embed=toss_embed)

    # Commit the transactions
    await self.bot.commit_sql_transaction(ctx.guild.id)
# End of sikkaa()


# End of file
