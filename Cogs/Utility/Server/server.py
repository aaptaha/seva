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

# Import discord.py stuff
from discord.ext import commands
from discord import StickerFormatType

# Import factory functions
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.member)
@commands.command(
    name="server",
    description=("Get information about the server in which command is run.\n"

                 "\nUsage: ```\n/aa server <optional flag>\n```\n"
                 "Optional flags are:\n"

                 "• `--icon`/`--चिह्न`/`--ચિહ્ન`/`--ಚಿಹ್ನೆ` for getting the "
                 "server's icon (Equivalent to `/aa avatar --server`).\n"

                 "• `--splash`/`--पत्र`/`--પત્ર`/`--ಪತ್ರ` for getting the "
                 "server's invite splash / background.\n"

                 "• `--banner`/`--प्रतिकृति`/`--પતાકા`/`--ಪತಾಕೆ` for getting "
                 "the server's banner.\n"

                 "• `--discovery`/`--खोज`/`--શોધ`/`--ಶೋಧ` for getting the "
                 "server's discovery splash.\n"

                 "\nCooldown: 10 seconds"),
    brief="Get info on server and its images!",
    aliases=[
        "serverinfo", "server_info", "guild_info", "सङ्घ", "संघ",
        "સઙ્ઘ", "સંઘ",
        "ಸಙ್ಘ", "ಸಂಘ"
    ]
)
@commands.guild_only()
# Command definition starts
async def sangh(self, ctx: commands.Context, flag: str = None) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    guild = ctx.guild

    owner = guild.owner
    if owner is None:
        owner = await guild.fetch_member(guild.owner_id)

    # Use the avatar command
    if flag in ("--icon", "--चिह्न", "--ચિહ્ન", "--ಚಿಹ್ನೆ"):
        avatar_command = self.bot.get_command("avatar")
        await avatar_command(ctx, member=None, identifier="--server")
        return

    icon_url = None if guild.icon is None else guild.icon.with_size(4096).url

    info = create_embed(ctx, title=guild.name, description=guild.description,
                        thumbnail=icon_url)

    if flag in ("--splash", "--पत्र", "--પત્ર", "--ಪತ್ರ"):
        if guild.splash is None:
            no = _("No custom invite background set for this server!")
            if guild.premium_tier < 1:
                no += "\n" + _("Get to lvl 1 first!")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
        else:
            info.set_image(url=guild.splash.with_size(4096).url)
            await ctx.send(embed=info)
        return

    elif flag in ("--banner", "--प्रतिकृति", "--પતાકા", "--ಪತಾಕೆ"):
        if guild.banner is None:
            no = _("No banner set for this server!")
            if guild.premium_tier < 2:
                no += "\n" + _("Get to lvl 2 first!")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
        else:
            info.set_image(url=guild.banner.with_size(4096).url)
            await ctx.send(embed=info)
        return

    elif flag in ("--discovery", "--खोज", "--શોધ", "--ಶೋಧ"):
        if guild.discovery_splash is None:
            no = _("No discovery splash set for this server!")
            if "DISCOVERABLE" not in guild.features:
                no += "\n" + _("Get this server on server discovery first!")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
        else:
            info.set_image(url=guild.discovery_splash.with_size(4096).url)
            await ctx.send(embed=info)
        return

    info.add_field(name=_("ID"),
                   value=format_number(guild.id, ctx=ctx, commas=False))

    info.add_field(name=_("Owner"), value=owner.mention)

    founded_on = self.get_formatted_timestamp_str(guild.created_at)
    founded_on += self.get_roughly_relative_str(ctx, guild.created_at)
    info.add_field(name=_("Founded on"), value=founded_on, inline=False)

    info.add_field(name=_("Level"), value=format_number(guild.premium_tier,
                                                        ctx=ctx))

    info.add_field(
        name=_("Boosts"),
        value=format_number(guild.premium_subscription_count, ctx=ctx)
    )

    len_animated = sum(int(sticker.format in (StickerFormatType.apng,
                                              StickerFormatType.lottie))
                       for sticker in guild.stickers)
    sticker_str = _("{num_total_stickers} [{num_animated_stickers} animated]")
    sticker_str = sticker_str.format(
        num_total_stickers=format_number(len(guild.stickers), ctx=ctx),
        num_animated_stickers=format_number(len_animated, ctx=ctx)
    )
    info.add_field(name=_("Sticker count"), value=sticker_str)

    info.add_field(name=_("Member count"),
                   value=format_number(guild.member_count, ctx=ctx))

    info.add_field(name=_("Role count"),           # -1 for removing @everyone
                   value=format_number((len(guild.roles) - 1), ctx=ctx))

    len_animated = sum(1 for _ in filter(lambda e: e.animated, guild.emojis))
    emoji_str = _("{num_total_emojis} [{num_animated_emojis} animated]")
    emoji_str = emoji_str.format(
        num_total_emojis=format_number(len(guild.emojis), ctx=ctx),
        num_animated_emojis=format_number(len_animated, ctx=ctx)
    )
    info.add_field(name=_("Emoji count"), value=emoji_str)

    space = " _ _ _ _ _ _"  # To add spaces after a field name

    verification_level = str(guild.verification_level)
    match verification_level:
        case "highest":
            verification_level = _("Highest")
        case "high":
            verification_level = _("High")
        case "medium":
            verification_level = _("Medium")
        case "low":
            verification_level = _("Low")
        case "none":
            verification_level = _("None")
        case _:
            raise RuntimeError("Unexpected verification level.")

    info.add_field(name=(_("Verification level") + space),
                   value=verification_level)

    mfa = _("Yes") if guild.mfa_level else _("No")
    info.add_field(name=(_("2FA enabled") + space), value=mfa)

    if guild.system_channel is None:
        system_channel = _("None")
    else:
        system_channel = guild.system_channel.mention
    info.add_field(name=_("System messages channel"), value=system_channel)

    info.add_field(name=_("Number of categories"),
                   value=format_number(len(guild.categories), ctx=ctx))

    num_channs = len(guild.channels) - len(guild.categories)  # As in UI lingo
    chann_str = _("{num_channels} "
                  "[{num_text} text, {num_vc} voice, and {num_stage} stage]")
    chann_str = chann_str.format(
        num_channels=format_number(num_channs, ctx=ctx),
        num_text=format_number(len(guild.text_channels), ctx=ctx),
        num_vc=format_number(len(guild.voice_channels), ctx=ctx),
        num_stage=format_number(len(guild.stage_channels), ctx=ctx)
    )
    info.add_field(name=_("Number of channels"), value=chann_str)

    if guild.features:
        features = ", ".join(guild.features).title().replace("_", " ")
        features = features.replace("Url,", "URL,").replace("Vip ", "VIP ")
        info.add_field(name=_("Features"), value=features, inline=False)

    await ctx.send(embed=info)
# End of sangh()


# End of file
