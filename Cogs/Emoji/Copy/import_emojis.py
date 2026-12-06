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

# Import standard library dependencies
import asyncio
import re

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.ask import ask_text
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import helpers from add command
from ..Add.check_for_slots import slot_available


async def import_emojis(
    self,
    ctx: Context,
    fool: str
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    if ctx.author.id in self.copy_emoji_user_cache:
        fail = _("You have already started an import in another server. Wait.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    try:
        guild_ids = self.copy_emoji_cache[ctx.author.id]

    except KeyError:
        fail = _("Yo {fool}, either\nWrong server\nNo export cmd\nLate.")
        fail = fail.format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    else:
        if guild_ids[0] != ctx.guild.id:
            no = _("Yo {fool}").format(fool=fool) + ", "
            if self.copy_emoji_cache[ctx.author.id][2]:
                no += _("\n(1) In wrong server, and\n(2) Importing already.")
            else:
                no += _("you are in the wrong server.")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return

        elif self.copy_emoji_cache[ctx.author.id][2]:
            no = _("Already started the import process!\nAre you okay?")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return

        else:
            source_guild_id = guild_ids[1]
            self.copy_emoji_cache[ctx.author.id][2] = True  # Process started

    # Get the guild object
    guild = self.bot.get_guild(source_guild_id)

    # Cannot find guild. Should not happen tbh
    if guild is None:
        fail = _("Weird... Can't find server with ID {ID}.\nMake sure no rem.")
        fail = fail.format(ID=source_guild_id)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    member = guild.get_member(ctx.author.id)

    if member is None:
        try:
            member = await guild.fetch_member(ctx.author.id)
        except discord.Forbidden:
            no = _("Can't access {server}!\nMake sure no remove.")
            no = no.format(server=guild.name)
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return

    member_roles = set(member.roles)

    if len(guild.emojis) == 0:
        fail = _("Lol {fool}, {server} has no custom emoji!\nPranked by mod.")
        fail = fail.format(fool=fool, server=guild.name)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Sets to populate emojis
    static_emojis, animated_emojis = set(), set()

    for emoji in guild.emojis:
        # Check if bot can access emoji
        if emoji.available:
            # Check if emoji is accessible to the user
            # emoji.roles is a list of roles which can access the emoji
            # Empty list implies it is unrestricted
            if not emoji.roles or set(emoji.roles).intersection(member_roles):
                # Populate the sets
                if emoji.animated:
                    animated_emojis.add(emoji)
                else:
                    static_emojis.add(emoji)

    # Number of emojis slots a server has
    if len(static_emojis) == 0 and len(animated_emojis) == 0:
        fail = _("You/me/both don't have access to any emoji on {server}!")
        fail = fail.format(server=guild.name)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Send disclaimer telling about Discord ratelimits of 50/hr & bot hanging
    if 50 < len(static_emojis) + len(animated_emojis):
        title = _("More than 50 emojis to add!")
        # TRANSLATORS: This can be markdown.
        ok = _("Disclaimer about ratelimit.") + "\n\n"
        ok += _("Also, don't add more emojis while the process in progress.")
        ok += "\n\n" + _("To continue, react with 👍 under 30 seconds.")
        disclaimer = await ctx.send(embed=create_embed(ctx, title=title,
                                                       description=ok))
        await disclaimer.add_reaction("👍")  # For the user to react

        def ok_check(react: discord.Reaction, user: discord.User) -> bool:
            if (
                react.message.id == disclaimer.id
                and react.emoji == "👍"
                and user == ctx.author
            ):
                return True
            else:
                return False
        # End of ok_check()

        try:
            await self.bot.wait_for("reaction_add", timeout=30, check=ok_check)
        except asyncio.TimeoutError:
            no = _("Since you didn't react, I'm not going to continue.")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            ctx.command.reset_cooldown(ctx)
            return
    # End of disclaimer's if block

    # Allow for appending/prepending to names of all emojis

    to_modify = (_("Do you want to prepend/append to all emoji names?") + "\n"
                 + "\n" + _("React (10s) ☑️ prepend / ✅ append / ❎ if not."))
    modify_reactions = ("☑️", "✅", "❎")

    modify = await ctx.send(embed=create_embed(ctx, description=to_modify))
    for reaction in modify_reactions:
        await modify.add_reaction(reaction)  # For the user to react

    def append_check(reaction: discord.Reaction, user: discord.User) -> bool:
        if (
            reaction.message.id == modify.id
            and reaction.emoji in modify_reactions
            and user == ctx.author
        ):
            return True
        else:
            return False
    # End of append_check()

    try:
        reaction, user = await self.bot.wait_for("reaction_add", timeout=10,
                                                 check=append_check)
    except asyncio.TimeoutError:
        prepend = None
    else:
        if reaction.emoji == "☑️":
            prepend = True
        elif reaction.emoji == "✅":
            prepend = False
        else:  # ❎
            prepend = None

    # We delete regardless
    await modify.delete()

    if prepend is not None:
        # Ask for the text to attach in a pop-up form
        if prepend:
            prompt, label = _("Type the prefix under 60s."), _("Prefix")
        else:
            prompt, label = _("Type the suffix under 60s."), _("Suffix")

        attach = await ask_text(
            ctx, prompt, label=label, timeout=60,
            timeout_content=_("Seems like you're a slo-mo. "
                              "Continuing w/o modifying name.")
        )

        if attach is None:  # Timed out
            attach = ""
        elif re.fullmatch("[a-zA-Z0-9_]+", attach) is None:
            fail = _("Emoji name must be alphanum!\n"
                     "Allowed chars [a-zA-Z0-9_]+.")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
            return

    # End of prepend/append functionality stuff

    await ctx.send(_("Okay, please wait. Adding the emojis..."))
    self.copy_emoji_user_cache[ctx.author.id] = None  # Store for blocking

    # Not translating reason which is recorded in audit logs
    reason = "Part of emojis imported from {server} by {user}."
    reason = reason.format(server=guild.name, user=ctx.author.name)
    failed_emojis = set()
    add_emoji = self.bot.get_command("add_emoji")
    added_emojis = ""

    # Add the emoji
    for emoji_set in (static_emojis, animated_emojis):
        for emoji in emoji_set:
            # TRANSLATORS: This is for emoji type, used in subsequent strings
            type_str = _("animated") if emoji.animated else _("static")

            if not slot_available(ctx, (not emoji.animated)):
                fail = _("Can't add more {type} emojis; slots full; Stopped.")
                fail = fail.format(type=type_str)
                await ctx.send(embed=create_embed(ctx, description=fail))
                break

            if prepend is None:
                name = emoji.name  # We don't modify emoji names
            else:
                if prepend:
                    name = attach + emoji.name
                else:
                    name = emoji.name + attach

            while True:
                try:
                    new_emoji = await add_emoji(
                        ctx, name, emoji, emoji_type=f"--{type_str}",
                        from_another_command=True, custom_reason=reason
                    )

                except asyncio.TimeoutError:
                    fail = _("Probably hit the ratelimit. Resuming after 1h.")
                    await ctx.send(fail)
                    await asyncio.sleep(3600)
                    # No break to try again

                except Exception as e:
                    # Most exceptions are handled in the add_emoji command.
                    # Regardless, putting it here for some coping.
                    fail = _("Encountered an error. Report in Meta server.")
                    fail += "\n```\n" + str(e) + "\n```"
                    await ctx.send(embed=create_embed(ctx, error=True,
                                                      no_donate_str=True,
                                                      description=fail))
                    # TRANSLATORS: Here em is an actual emoji is used.
                    no = _("Cannot add {emoji}.").format(emoji=str(emoji))
                    await ctx.send(no)
                    failed_emojis.add(emoji)
                    break

                else:
                    if isinstance(new_emoji, discord.Emoji):
                        added_emojis += str(new_emoji) + " "
                    else:
                        no = _("Cannot add {emoji}.").format(emoji=str(emoji))
                        await ctx.send(no)
                        failed_emojis.add(emoji)
                    break
            # End of while

            # Sleep for a second
            await asyncio.sleep(1)
        # End of for loop over a set
    # End of for loop over the tuple of sets

    if added_emojis:
        await ctx.send(embed=create_embed(ctx, title=_("Added new emojis!"),
                                          description=added_emojis,
                                          footer_action=_("Added")))
    else:
        fail = _("Cannot add any emoji :(")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))

    # Remove from cache
    if ctx.author.id in self.copy_emoji_cache:
        del self.copy_emoji_cache[ctx.author.id]
    if ctx.author.id in self.copy_emoji_user_cache:
        del self.copy_emoji_user_cache[ctx.author.id]
# End of import_emojis()


# End of file
