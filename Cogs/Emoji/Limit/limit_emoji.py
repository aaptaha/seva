"""
Copyright (C) 2020  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Define strings to use later
DESCRIPTION_LE = """
Limit custom emojis to be accessible/inaccessible by specific roles only.
That is, you can set role based permissions on a custom emoji in the server.

Usage: /aa limit_emoji <emoji> <@roles> <flag>

- You can use either the emoji (for eg. `:keke:`) or use emoji name (`keke`).

- You can specify multiple roles.

- If you want to remove all permissions from a role (sorta like factory reset \
it), don't specify any role and flag.

- Available flag is `--except`/`सिवाय`/`સિવાય`/`ಹೊರತು` which is used to \
*disallow* the specified roles to have access to the emoji. Discord can only \
allow roles for an emoji, so this allows all the other roles instead. Hence:
  - People having another role too can still use the emoji.
  - People having no other role can't use the emoji.
  - Roles made later can't use the emoji, until you use this again.

- Bot roles can't be used, as bots don't need emojis.

- As of 06/08/2021 hrs IST, the owner is not immune to this and hence \
even the owner could see emoji being vanished for him. Similarly for any \
administrators. This is apparently how Discord sets the permissions.

Examples: ```
/aa limit_emoji :keke: @jokers --> (Only people with @jokers will have access \
to :keke:)
/aa le :keke: @normies --except  --> (Everyone except those with @normies can \
use :keke:)
/aa limit_emoji :royal_kek: @Kings @Queens @Ministers @Army @Owner
/aa le :keke:  --> (Removes role perms from the emoji, anyone can use it now)
```\

Note that any command invocation **overwrites** the permissions on the emoji.

Aaptaha needs `manage emojis` permission to use this command.
You need `manage emojis`, `manage messages`, and `manage roles` permissions \
for using this command.

If you have allowed someone access to an emoji which they didn't have \
earlier, they may not see it immediately. In that case, they will need to \
restart Discord.

Cooldown: 5 seconds serverwide.
"""


# Command decorators
@commands.command(
    name="limit_emoji",
    description=DESCRIPTION_LE,
    brief="Pseudo-censorship on people with/without certain roles.",
    aliases=["le", "सीमित_करो", "સીમિત_કરો", "ಸೀಮಿತಗೊಳಿಸು"]
)
@commands.has_permissions(
    manage_messages=True,
    manage_roles=True,
    manage_emojis=True
)
@commands.cooldown(1, 5, commands.BucketType.guild)
@commands.guild_only()
# Command definition starts
async def seemit_karo(
    self, ctx: commands.Context,
    emoji: Union[discord.Emoji, str] = None,
    roles: commands.Greedy[discord.Role] = None,
    flag: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check if bot we can actually add emojis
    if not ctx.guild.me.guild_permissions.manage_emojis:
        fail = _("{fool} mod, give `manage emojis` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if emoji
    if emoji is None:
        fail = _("What are you limiting?\nWho made you a moderator?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if the custom emoji belongs to the server
    if isinstance(emoji, str) or emoji.guild_id != ctx.guild.id:
        fail = _("Nice try, but I'm not Thanos.\n"
                 "Try next time with __this server's__ custom emojis.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # If requested to allow all roles *except* the given roles
    disallow = flag in ("--except", "सिवाय", "સિવાય", "ಹೊರತು")

    # Check if roles supplied
    if roles is None:
        if not emoji.roles:  # Empty list
            if disallow:
                no = _("Which roles are you disallowing?") + "\n"
            else:
                no = _("Which roles are you allowing?") + "\n"
            no += _("This emoji is already unrestricted. Quit being a mod.")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
        else:
            reason = _("Free speech imposed by {mod}.")
            reason = reason.format(mod=ctx.author.name)
            await emoji.edit(name=emoji.name, roles=[], reason=reason)
            title = _(":{emoj}: is now unrestricted!").format(emoj=emoji.name)
            freed = _("Allowed everyone to use that emoji!")
            embed = create_embed(title=title, description=freed, footer=reason,
                                 footer_icon=ctx.author.display_avatar.url)
            await ctx.send(str(emoji), embed=embed)
        return

    # Bot roles can't be used, as bots don't need emojis. (The booster role
    # can be, since it's a nice one for limiting emojis.)
    if bot_roles := [role for role in roles if role.is_bot_managed()]:
        fail = _("Bot roles can't be used for emojis: {roles}")
        fail = fail.format(roles=", ".join(role.mention for role in bot_roles))
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if disallow:
        # Note: `roles` is the given role list by user. Leave out @everyone,
        # as everyone could use the emoji with it, and bot roles.
        allowed_roles = [role for role in ctx.guild.roles
                         if role not in roles and not role.is_default()
                         and not role.is_bot_managed()]
    else:
        allowed_roles = roles

    # No roles (like if all were excluded) would make the emoji unrestricted
    # instead, so stop
    if not allowed_roles:
        fail = _("No roles left to allow!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Edit the role and aid in the censorship
    try:
        reason = _("Exclusivity imposed by {mod}.").format(mod=ctx.author.name)
        await emoji.edit(name=emoji.name, roles=allowed_roles, reason=reason)
    except discord.Forbidden:
        fail = _("An error occurred. Try again __later__.\n(Forbidden 403)")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    except discord.HTTPException as e:
        fail = _("An error occurred. Try again __later__.\n(Code {code})")
        fail = fail.format(code=e.code)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    except Exception as e:
        fail = _("An error occurred. Try again __later__.")
        fail += f"\n```\n{e}\n```"
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
    else:
        title = _(":{emoji}: is now restricted!").format(emoji=emoji.name)
        if disallow:
            success = _("Successfully disallowed roles to use emoji {emoji}")
        else:
            success = _("Successfully allowed only roles to use emoji {emoji}")
        success = success.format(emoji=str(emoji)) + "\n\n"
        success += _("Note: Due to this, @everyone is disallowed to use it.")
        embed = create_embed(title=title, description=success, footer=reason,
                             footer_icon=ctx.author.display_avatar.url)
        await ctx.send(embed=embed)
# End of seemit_karo()


# End of file
