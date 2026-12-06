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
from random import randint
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
This command lets you bet money on dice. If you win you earn some money.
```
Number rolled | Multiple won
----------------------------
    00-59     |    0.00
    60-69     |    1.00
    70-97     |    1.25
    98-99     |    2.00
     100      |    4.00
```
Here are some ways to bet ₹5 on dice: ```
/aa betroll 5
/aa br 5
/aa पासा 5
/आ पासा 5
```
Cooldown: 4.5 seconds per user
"""


# Command decorators
@commands.cooldown(1, 4.5, commands.BucketType.member)
@commands.command(
    name="betroll",
    description=DESCRIPTION_BF,
    brief="Bet money on dice",
    aliases=["br", "पासा", "પાસો", "ದಾಳ"]
)
@commands.guild_only()
# Command definition starts
async def paasaa(self, ctx: commands.Context, amount: Optional[float]) -> None:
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

    # Choose a random number
    result = randint(1, 100)

    # Mahabharata's gambling GIF
    roll_embed = create_embed(ctx, title=_("Rolling"),
                              footer_action=_("Rolled"),
                              image=asset_url(source=__file__,
                                              path="Assets/chausar.gif"))
    roll = await ctx.send(embed=roll_embed)

    # ctx.author is watching the gif
    await asyncio.sleep(2.75)

    # Now determine if bet was successful
    if result >= 60:

        # Amount won (in paise), as in the table in the description
        if result < 70:
            won = amount
        elif result < 98:
            won = int(amount * 1.25)
        elif result < 100:
            won = amount * 2
        else:
            won = amount * 4

        # Credit money
        await self.bot.execute_sql(
            "UPDATE bank SET paise=paise+? WHERE user=?;",
            params=(won, ctx.author.id), guild_id=ctx.guild.id
        )

        # Send khush-khabri
        roll_embed.title = _("Congratulations!")
        roll_embed.description = _("You rolled {result}!") + "\n"
        roll_embed.description += _("You bet ₹{amount} and won ₹{won}!")
        roll_embed.description = roll_embed.description.format(
            result=format_number(result, ctx=ctx),
            amount=format_number(amount / 100, ctx=ctx),
            won=format_number(won / 100, ctx=ctx)
        )
        roll_embed.set_thumbnail(url=asset_url(
            source=__file__, path="Assets/shakuni_sad.png"
        ))
    # End of satisying winning condition

    else:  # Lost bet, send condolences
        roll_embed.title = _("Ouch!")
        roll_embed.description = _("You rolled {result}!") + "\n"
        roll_embed.description += _("Told you gambling is bad.")
        roll_embed.description = roll_embed.description.format(
            result=format_number(result, ctx=ctx)
        )
        roll_embed.set_thumbnail(url=asset_url(
            source=__file__, path="Assets/shakuni_happy.png"
        ))

    # Remove the gif from earlier (passing discord.Embed.Empty as URL)
    roll_embed.set_image(url=None)

    # Send the embed indicating the result
    await roll.edit(embed=roll_embed)

    # Commit the transactions
    await self.bot.commit_sql_transaction(ctx.guild.id)
# End of paasaa()


# End of file
