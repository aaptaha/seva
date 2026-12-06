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
from random import choice

# Import external dependencies
import aiosqlite

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.cooldown(1, 86400, commands.BucketType.member)  # 60*60*24 == 86400
@commands.command(
    name="daily",
    description="Get daily money!\n\nUsage: `/aa daily`\n\nCooldown: 24 hours",
    brief="Get daily money!",
    aliases=["प्रातः", "પ્રાતઃ", "ಪ್ರಾತಃ"]
)
@commands.guild_only()
# Command definition starts
async def praataha(self, ctx: commands.Context) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    # Open database and give daily
    try:
        # Open the account if missing (like if they joined while I was off)
        await self.bot.open_bank_accounts(ctx.guild.id, ctx.author.id)

        await self.bot.execute_sql(
            "UPDATE bank SET paise=paise+? WHERE user=?;",
            params=(20_00, ctx.author.id), guild_id=ctx.guild.id
        )
    except aiosqlite.Error:
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=self.db_error(ctx)))
        return
    else:
        # Commit the transaction
        await self.bot.commit_sql_transaction(ctx.guild.id)

    # Send message
    title = _("₹20 have been credited to your account!")

    description = choice((
        _("Enjoy your Maggi! 🍜"),
        _("Go and eat Yippee noodles now! 🍜"),
        _("A gujia would be nice! 🥟"),
        _("Kurkure vs Lays, who wins? Pepsico Inc. 🏢"),
        _("~~Still can't buy a bottle of Pepsi with that money~~ 🥤"),
        _("~~Gamble it~~ 🎲"),
        _("Collect more money to become rich! 🤑"),
        _("Hope you are happy! 😄"),
        _("I guess you can buy a chocolate or two. 🍫"),
        _("I like Pulse. 🍬"),
        _("Enjoy some hygenic street food! 🍲"),
        _("Drink some milk, because that's what heroes do! 🥛")
    ))

    description += "\n" + _("||Bruh no, you can't withdraw 'em using GPay.||")

    daily_embed = create_embed(ctx, title=title, description=description,
                               thumbnail=asset_url(source=__file__,
                                                   path="Assets/money.png"))

    await ctx.send(embed=daily_embed)
# End of praataha()


# End of file
