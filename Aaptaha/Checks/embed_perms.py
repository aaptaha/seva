"""
Copyright (C) 2024  Gouenji Shuuya <aaptaha@gmail.com>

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
from random import shuffle

# Import external dependencies
from cachetools import TTLCache

# Import discord.py stuff
from discord.ext.commands import Context

# Import the translation function
from Factory.translator import anuvaadak


###############################################################################


async def embed_bhej_sakte_hain_kya(ctx: Context) -> bool:
    """Check for required perms for sending embeds before invoking."""
    self = embed_bhej_sakte_hain_kya
    _ = anuvaadak(source=__file__, ctx=ctx)

    self.ratelimited_channels.expire()  # Free up memory
    bot = ctx.bot

    if ctx.guild is not None:  # Need to check for perms only in guilds
        permissions = ctx.channel.permissions_for(ctx.guild.me)

        # Check if channel is not whitelisted
        if not await bot.is_channel_whitelisted(ctx=ctx):
            if ctx.interaction is not None:
                await ctx.send(_("This channel is not whitelisted."))
                return False

            # React so that people know bot is working, but won't send message
            if permissions.add_reactions:
                if ctx.channel.id not in self.ratelimited_channels:
                    # Add channel in ratelimit TTLCache
                    self.ratelimited_channels[ctx.channel.id] = None

                    if not permissions.external_emojis:
                        await ctx.message.add_reaction("👎")
                    else:
                        # React with a random emoji out of these
                        emoji_ids = [754614787282960487, 834804036846616586,
                                     752105518184661082, 774977113165266984]
                        shuffle(emoji_ids)
                        for emoji_id in emoji_ids:
                            if (emoji := bot.get_emoji(emoji_id)) is not None:
                                await ctx.message.add_reaction(emoji)
                                break
                        else:  # No emoji found in cache
                            await ctx.message.add_reaction("👎")

            return False

        # Check for send_msg perms in a guild is already done in on_message
        if not permissions.embed_links:
            await ctx.send(_("Need embed perms."))
            return False
    # End of if block

    if not bot.is_ready():  # If the bot cache is not loaded fully
        await ctx.send(_("🥱 5 minutes please, I was having a quick nap..."))
        return False

    return True
# End of embed_bhej_sakte_hain_kya()


# The ratelimit TTLCache used for avoiding ratelimits while reacting above
embed_bhej_sakte_hain_kya.ratelimited_channels = TTLCache(maxsize=float('inf'),
                                                          ttl=5)


###############################################################################


# End of file
