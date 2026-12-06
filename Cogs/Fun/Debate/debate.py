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
from random import shuffle
from typing import Optional

# Import external dependencies
import aiosqlite

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.translator import anuvaadak
from Factory.ui import create_button, create_view

# Import helper functions
from .conduct import conduct_debate
from .get_arena import get_debate_arena
from .file_handler import set_up_debate, clean_up_debate
from .validate import valid_inputs


# Define strings to use later
DESCRIPTION_DEBATE = """
Debate or discuss with others in a structured and civil way!

Ticket for the debate costs ₹20 per participant. The moderator earns ₹20.

Server manager needs to first set this up for the server using `/aa config` \
command. Only then can I conduct a debate.

Usage:
```
/aa debate <mentions of user(s)> <topic of debate>
``` \

Example:
```
/aa debate @User1#0001 @User2#0002 Aaptaha is the best bot.
``` \

Moderators will be pinged individually, one by one, to ask whether they would \
like to moderate the debate.

A new thread will be created specifically for the debate.

__During the debate:__

There are some commands you can use during the debate. They are as follows:

For participants:
- `@@end` to end argument and pass to the next person.
- `@@bye` to leave the debate.

For debate moderators:
- `@@stop` to stop the debate entirely.
- `@@shoo @AnnoyingUser69#0420` to remove a user from the debate.

Participants get 5 minutes each to make their arguments in a cyclic manner, \
the order is the same as that used in the command invocation, with the user \
being added at the last position.

Debate will go on indefinitely until either the debate is stopped by the \
moderator, or every other participant left / there is only one person left.

Except the moderator and the person whose chance is there to put forth their \
point, the permission to send messages will be removed from all other users \
and messages sent by them will be deleted so as to curb interruptions and \
trolling during the debate.

All messages will be logged in a file for future perusal. The file will be \
sent at the end of debate. The following conditions apply (because there is \
no point in going back on what one said ages ago):

- If users delete their messages during the course of debate, they won't be \
deleted from the file.
- Users can edit messages sent during their current chance only (i.e. latest \
revision of message will be recorded) . If they edit old messages, it won't \
be reflected in the file.
- Significant removal/editing of text while editing will be logged.
- Moderator's edits are not logged. They're supposed to be the mature guys.

The file will be in markdown format. So you can use a markdown reader to view \
them as intended.

All data is deleted at my end after debate is over. In case there is a need \
to force delete, an admin must use `/aa debate #debate-channel --clear`, \
where `#debate-channel` is an optional mention of the debate channel (so that \
threads may be archived).

Cooldown: 60 seconds serverwide.
"""


# Command decorators
@commands.cooldown(1, 60, commands.BucketType.guild)
@commands.command(
    name="debate",
    description=DESCRIPTION_DEBATE,
    brief="Debate / Discuss civilly with someone one-on-one!",
    aliases=[
        "discussion", "तर्क", "वाद", "તર્ક", "વાદ",
        "ತರ್ಕ", "ಚರ್ಚೆ", "ವಾದ"
    ]
)
@commands.guild_only()
# Command definition starts
async def tarka(
    self,
    ctx: commands.Context,
    debate_channel: Optional[discord.TextChannel],
    to_pwn: commands.Greedy[discord.Member],
    *,
    topic: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Clean all previous data, if requested. (to_pwn is an empty list, not
    # None, when no one is mentioned.)
    if (
        not to_pwn
        and topic == "--clear"
        and ctx.author.guild_permissions.administrator
    ):
        await clean_up_debate(ctx.guild.id, debate_channel)
        if ctx.guild.id in self.bot.guild_under_debate:
            del self.bot.guild_under_debate[ctx.guild.id]

        await ctx.send(embed=create_embed(
            ctx,
            title=_("Cleaned up!"),
            description=_("All previous debate data, if any, has been "
                          "removed.")
        ))
        return

    if ctx.guild.id in self.bot.guild_under_debate:
        fail = _("There is already a debate ongoing in the server!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if to_pwn is not None:
        # Remove duplicates and add ctx.author at the end.
        to_pwn = list(m for m in dict.fromkeys(to_pwn) if m != ctx.author)
        to_pwn.append(ctx.author)

    if not await valid_inputs(ctx, to_pwn, topic):  # The checks on inputs
        return

    arena = await get_debate_arena(self.bot, ctx)

    if arena is None:
        return
    else:
        debate_text, debate_mod_role = arena

    mentions = " ".join(member.mention for member in to_pwn)

    if len(mentions) > 2000:
        mentions = None  # Message limit is 2000 chars

    # The topic, and what to do (which is struck off after 30 seconds)
    topic_part = (_("The proposed debate topic is:")
                  + f" \n```\n{topic}\n```\n")
    react_part = _("Mentioned people, react with ✅ in 30s to confirm.")

    ask_embed = create_embed(
        ctx,
        title=_("Do you want to get involved in a constructive debate?"),
        description=(topic_part + react_part),
        footer_action=_("Debate proposed"),
        thumbnail=asset_url(source=__file__, path="Assets/debate.png")
        )

    ask = await ctx.send(content=mentions, embed=ask_embed)
    await ask.add_reaction("✅")  # For others user to react

    agreed = set()
    to_pwn_set = set(to_pwn)

    def check(reaction: discord.Reaction, user: discord.Member) -> bool:
        if (
            reaction.message.id == ask.id
            and reaction.emoji == "✅"
            and user in to_pwn_set
            and user not in agreed
        ):
            agreed.add(user)
            return agreed == to_pwn_set  # All should agree
        else:
            return False
    # End of check()

    try:
        await self.bot.wait_for("reaction_add", timeout=30, check=check)
    except asyncio.TimeoutError:
        fail = _("Not everyone agreed, {author}.")
        fail = fail.format(author=ctx.author.mention)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    finally:
        # We need to strike off the reaction request regardless
        ask_embed.description = topic_part + "~~" + react_part + "~~"
        await ask.edit(content=mentions, embed=ask_embed)

    if agreed != to_pwn_set:  # Exception occurred, as react_check is False
        return

    # Check for money for all users

    broke = ""  # Mentions of broke people.

    for member in to_pwn:
        try:
            # Open the account if missing (like if they joined while I was off)
            await self.bot.open_bank_accounts(ctx.guild.id, member.id)

            check_cursor = await self.bot.execute_sql(
                "SELECT paise FROM bank WHERE user=?;", params=[member.id],
                guild_id=ctx.guild.id, cursor=True
            )
        except aiosqlite.Error:
            await ctx.send(embed=create_embed(ctx, error=True,
                                              no_donate_str=True,
                                              description=self.db_error(ctx)))
            return
        else:
            row = (await check_cursor.fetchall())[0][0]
            await check_cursor.close()

        # Check if user has the required amount
        if row < 2000:
            broke += member.mention + " "

    if broke:  # Not an empty string
        fail = _("Too broke for the debate (₹20):") + "\n\n" + broke
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Get arbitrators
    if len(debate_mod_role.members) < 1:
        fail = _("No one has the {role} role to moderate.")
        fail = fail.format(role=debate_mod_role.mention)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    mods = debate_mod_role.members.copy()
    moderator = None
    shuffle(mods)

    async def view_on_timeout(view: discord.ui.View) -> None:
        """For the view below."""
        apologies = _("Sorry for the mention, {mod}. It was for debate "
                      "moderation.")
        apologies = apologies.format(mod=view.message.mentions[0].mention)
        await view.message.edit(content=apologies, view=None)
    # End of view_on_timeout()

    # The buttons to answer, and the text to ask
    yes, no = _("Yes!"), _("No.")
    ask_mod = _("{mod}, would you kindly moderate this debate?")

    for mod in mods:
        if mod in to_pwn_set:  # Neutrality 100
            continue

        view = create_view(
            ctx,
            timeout=20,
            allowed_user_ids=set([mod.id]),
            on_timeout=view_on_timeout,
            items=[
                create_button(label=yes, style=discord.ButtonStyle.success),
                create_button(label=no, style=discord.ButtonStyle.danger)
            ]
        )

        view.message = await ctx.send(ask_mod.format(mod=mod.mention),
                                      view=view)
        await view.wait()

        if view.value is None or view.value.startswith(no):
            del view
            continue
        else:
            moderator = mod
            break  # He agrees
    else:
        fail = _("{author}, you {fool}: nobody wants to moderate.")
        fail = fail.format(author=ctx.author.mention, fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    await ctx.send(embed=create_embed(
        ctx,
        title=_("Okay!"),
        description=_("Head over to {channel} and debate!").format(
            channel=debate_text.mention
        ))
    )

    comfy_emoji = self.bot.get_emoji(949259302676357120)

    debate_info = create_embed(
        title=f"**{topic}**",
        description=(_("Let's see an interesting debate on the above topic!")
                     + " "
                     + ("🙂" if comfy_emoji is None else str(comfy_emoji))),
        thumbnail=asset_url(source=__file__, path="Assets/debate.png")
    )
    debate_info.add_field(name=("**" + _("Moderator") + "**"),
                          value=moderator.mention)
    debate_info.add_field(name=("**" + _("Participants") + "**"), inline=False,
                          value="\n".join(mem.mention for mem in to_pwn))

    start_msg = await debate_text.send(embed=debate_info)

    debate_thread = await debate_text.create_thread(
        name=topic[:100],  # Thread names can have at most 100 characters
        message=start_msg,
        reason=f"Debate requested by {ctx.author}. Moderated by {moderator}."
    )

    self.bot.guild_under_debate[ctx.guild.id] = debate_thread.id
    await set_up_debate(topic, debate_thread.id, ctx.guild, moderator, to_pwn)

    # Debit money from participants.
    for member in to_pwn:
        await self.bot.execute_sql(
            "UPDATE bank SET paise=paise-? WHERE user=?;",
            params=(20_00, member.id), guild_id=ctx.guild.id
        )

    # Add money to moderator (opening the account if there's none).
    await self.bot.open_bank_accounts(ctx.guild.id, moderator.id)
    await self.bot.execute_sql(
        "UPDATE bank SET paise=paise+? WHERE user=?;",
        params=(20_00, moderator.id), guild_id=ctx.guild.id
    )

    await self.bot.commit_sql_transaction(ctx.guild.id)

    # Start conducting the debate now.
    try:
        await conduct_debate(self.bot, ctx, moderator, to_pwn, debate_thread)
    except Exception:
        err = _("Fatal error in debate. Please report!")
        await ctx.send(embed=create_embed(ctx, error=True, description=err))

    await clean_up_debate(debate_thread)
    del self.bot.guild_under_debate[ctx.guild.id]
# End of tarka()


# End of file
