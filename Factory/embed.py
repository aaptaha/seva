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
from random import choice
from typing import Union

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import translator
from Factory.translator import anuvaadak

# Import asset links
from Factory.asset_url import asset_url


def create_embed(
    ctx: Context = None,
    *,
    error: bool = False,
    no_donate_str: bool = False,
    bold_description: bool = None,
    title: str = None,
    description: str = None,
    footer: str = None,
    footer_action: str = None,
    footer_icon: str = None,
    image: str = None,
    thumbnail: str = None,
    color: int = None,
    author: Union[discord.Member, discord.User] = None
) -> discord.Embed:
    _ = anuvaadak(source=__file__, ctx=ctx)

    if error:
        create_embed.errors_generated += 1

    if color is None or not (0 <= color <= 0xffffff):
        color = choice((0xff9933, 0xfffffe, 0x00080, 0x138808))  # Flag colours
        # 0xffffff mysteriously doesn't render white as on 27/5/2020 1410 IST
    elif color == 0xffffff:
        color = 0xfffffe

    embed = discord.Embed(color=color)

    if title is not None:
        embed.title = title

    # If we aren't appending the donation string, bolding error will look bad
    if no_donate_str:
        bold_description = False

    if description is not None:

        # Bolden the description if requested or error in the error embed
        if bold_description or (error and (bold_description is None)):
            if description.count("```") < 2:
                # Bold each line
                description = "\n".join("**" + line + "**" if line else ""
                                        for line in description.split("\n"))
            else:
                # A code block supplied, so bolding should be skipped there
                # Currently supports only 1 delimiter per line, and ending
                # should have its own line.
                new_desc = ""
                need_next_delim = False

                for line in description.split("\n"):
                    new_desc += "\n"
                    if "```" in line:
                        index = line.find("```")
                        if index == 0:
                            new_desc += line
                            need_next_delim = not need_next_delim
                        elif not need_next_delim:
                            new_desc += f"**{line[:index]}**{line[index:]}"
                            need_next_delim = True
                        else:
                            new_desc += f"{line[:index+3]}**{line[index+3:]}**"
                            need_next_delim = False
                    elif need_next_delim:
                        new_desc += line
                    else:
                        new_desc += f"**{line}**"

                description = new_desc[1:]  # Remove the first new line

        if error and not no_donate_str:
            description += "\n" if description[-3:] == "```" else "\n\n"
            description += _("plz [vote and review]({link}) :-)").format(
                link="https://aaptaha.github.io/vote-topgg"
            )

        # Set the description in embed
        embed.description = description

    # "Requested/Attempted/<action> by" string to be set in footer
    def action_str() -> str:
        nonlocal footer_action

        if footer_action is None:
            footer_action = _("Attempted") if error else _("Requested")

        return _("{footer_action} by {name}.").format(
            footer_action=footer_action,
            name=ctx.author.display_name
        )
    # End of action_str()

    if footer is None:
        if ctx is not None:
            embed.set_footer(icon_url=ctx.author.display_avatar.url,
                             text=action_str())
        # else do nothing

    elif footer[:1] == "+" and ctx is not None:
        # Add extra text after act_by when "+" is the first char in footer
        act_by_and_misc = action_str() + " " + footer[1:]
        embed.set_footer(icon_url=ctx.author.display_avatar.url,
                         text=act_by_and_misc)

    elif footer_icon is None:
        # Just set the text
        embed.set_footer(text=footer)

    else:
        # Use the provided footer text and icon
        embed.set_footer(icon_url=footer_icon, text=footer)

    if image is not None:
        embed.set_image(url=image)

    if thumbnail is not None:
        embed.set_thumbnail(url=thumbnail)
    elif error:
        # No thumbnail given for error embed (Expected case)

        template = choice([  # Select random template from Assets/
            "aayehaaye.png",
            "bhai.png",
            "disappointed.png",
            "doge.png",
            "gadbad.png",
            "hurrphurr.png",
            "karlo.png",
            "modi.png",
            "offo.png",
            "raga.png",
            "shaktimaan.png"
        ])
        thumbnail = asset_url(source=__file__, path="Assets/" + template)

        embed.set_thumbnail(url=thumbnail)

    if author is not None:
        author_profile = f"https://discord.com/users/{author.id}"
        embed.set_author(name=author.name, url=author_profile,
                         icon_url=author.display_avatar.url)

    return embed
# End of create_embed()


create_embed.errors_generated = 0  # Attribute


def shorten(text: str, limit: int) -> str:
    """Cut the text to the limit (like Discord's limits for embeds), with …"""
    if len(text) <= limit:
        return text

    return text[:limit - 1] + "…"
# End of shorten()


# End of file
