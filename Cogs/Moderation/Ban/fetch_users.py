"""
Copyright (C) 2021  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import standard library stuff
import sys

# Import external dependencies
from cachetools import TTLCache

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.numbers import native_numerals
from Factory.translator import anuvaadak


async def fetch_users(
    self,
    ctx: Context,
    users: list[int]
) -> tuple[list[discord.User], str]:
    """Check if provided IDs to ban command are valid and fetch the users."""
    # Remove expired items from TTLCache meant to prevent API abuse
    fetch_users.api_user_id_not_found.expire()

    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    valid_length_user_ids = set()
    reason_prepend = ""
    error = False

    for index, user_id in enumerate(users):
        if user_id <= 9223372036854775807 and len(str(user_id)) > 16:
            valid_length_user_ids.add(user_id)
        else:
            # Everything from here will be in reason
            reason_prepend = " ".join(str(i) for i in users[index:])
            break

    users = []

    if valid_length_user_ids:  # Not an empty set
        users = []
        failed, not_found = "", ""

        for user_id in valid_length_user_ids:

            # Check if already banned
            try:
                await ctx.guild.fetch_ban(discord.Object(id=user_id))
            except discord.NotFound:
                pass  # Not banned; Go ahead with the program flow
            except discord.Forbidden:
                failed = _("I don't have access to guild. Please report!")
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=failed,
                                                  no_donate_str=True))
                raise
            except discord.HTTPException as e:
                httpexception = _("User {user_id} fetch HTTPException!")
                httpexception = httpexception.format(user_id=user_id)
                failed += "• " + httpexception + "\n\n"
                print(e, file=sys.stderr)
            else:
                already_banned = _("{fool}, user {id} is already banned.")
                already_banned = already_banned.format(fool=fool.title(),
                                                       id=user_id)
                not_found += "• " + already_banned + "\n\n"
                continue  # Go to next iteration of the loop

            # Could be a member not in cache
            if not ctx.guild.chunked:
                try:
                    member = await ctx.guild.fetch_member(user_id)
                except discord.NotFound:
                    pass  # Not in the server, so get the user below
                except discord.Forbidden:
                    failed = _("I don't have access to guild. Please report!")
                    await ctx.send(embed=create_embed(ctx, error=True,
                                                      description=failed,
                                                      no_donate_str=True))
                    raise
                except discord.HTTPException as e:
                    httpexception = _("Member {user_id} fetch HTTPException!")
                    httpexception = httpexception.format(user_id=user_id)
                    failed += "• " + httpexception + "\n\n"
                    print(e, file=sys.stderr)
                else:
                    if member is not None:
                        users.append(member)
                        continue

            # First find the user in cache, if not found, then try fetching

            user = self.bot.get_user(user_id)

            if user is not None:
                users.append(user)

            elif user_id in fetch_users.api_user_id_not_found:
                no_exist = _("User with ID {user_id} doesn't exist, {fool}.")
                no_exist = no_exist.format(fool=fool, user_id=user_id)
                not_found += "• " + no_exist + "\n\n"

            else:
                try:
                    user = await self.bot.fetch_user(user_id)
                except discord.NotFound:
                    no_exist = _("User with ID {user_id} "
                                 "doesn't exist, {fool}.")
                    no_exist = no_exist.format(fool=fool, user_id=user_id)
                    not_found += "• " + no_exist + "\n\n"
                    fetch_users.api_user_id_not_found[user_id] = None
                except discord.Forbidden:
                    failed = _("I don't have access to guild. Please report!")
                    await ctx.send(embed=create_embed(ctx, error=True,
                                                      description=failed,
                                                      no_donate_str=True))
                    raise
                except discord.HTTPException as e:
                    httpexception = _("User {user_id} fetch HTTPException!")
                    httpexception = httpexception.format(user_id=user_id)
                    failed += "• " + httpexception + "\n\n"
                    print(e, file=sys.stderr)
                else:
                    users.append(user)
        # End of for loop

        if not_found and len(not_found) > 4096:  # Max length of description
            not_found = "• "
            not_found += _("Cannot find multiple IDs which were provided.")

        if failed and len(failed) > 4096:
            failed = "• "
            failed += _("Errors were encountered. Please report!")

        combined = (not_found + "\n" + failed) if (not_found or failed) else ""

        # Change user id script to Devanagari, Gujarati or Kannada numerals
        combined = native_numerals(combined, ctx)

        if combined:  # Send errors if any
            error = True
            await ctx.send(embed=create_embed(
                ctx, error=True, description=combined.strip(),
                no_donate_str=bool(failed),  # Only if valid errors are there
            ))
    # End of if block

    return users, reason_prepend, error
# End of fetch_users()

# Attribute
fetch_users.api_user_id_not_found = TTLCache(maxsize=2000, ttl=300)


# End of file
