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
import re
from typing import Callable, Union
from urllib.parse import unquote as url_unquote

# Import external dependencies
import aiohttp

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.language import language_of
from Factory.translator import anuvaadak


# Get the set of dirty words to avoid posting NSFW embeds from Wikipedia.
# bad_words.txt has all the bad words, one per line, sorted. The list is made
# by simply combining all the words from the lists, and then removing words
# from it and adding other words. Everything has been converted to lowercase.

# Multiple sources have been used, viz.,
# https://github.com/LDNOOBW/ (Link continued below)
# List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words (CC-BY 4.0 License)
# https://github.com/turalus/encycloDB/ (GNU GPLv2 license)
# http://www.cs.cmu.edu/~biglou/resources/bad-words.txt

# Also added many other words myself, like "pornographic", etc., and
# Removed many words from cs.cmu.edu source (like assasinate, asian, etc.)
# And removed miscellenous common words when blocked makes the command unusable
# innocent queries too.

# encylcoDB is licensed under GNU GPLv2 license, which is a share-alike
# license. Hence, bad_words.txt is licensed under it.

# Read the list once, skipping empty lines
filepath = __file__.replace("wikipedia.py", "Wordfilter/bad_words.txt")
with open(filepath, encoding="utf-8") as f:
    bad_words = [word for word in f.read().split("\n") if word]

# Single words are matched with each word of the text, while phrases (having
# spaces) are searched in the whole text, so keep them in separate sets.
bad_words_dict = {
    "without_space": {word for word in bad_words if " " not in word},
    "with_space": {word for word in bad_words if " " in word},
}


def text_has_bad_words(text: str) -> bool:
    """Check if any bad or NSFW word is present."""

    text = text.lower()  # Lowercase everything for matching

    return (
        # Check each word in the text
        any(word in bad_words_dict["without_space"] for word in
            re.split(r" |-|,|\.|\"|'|/", text))

        # Check if word in the text
        or any(word in text for word in bad_words_dict["with_space"])
    )
# End of text_has_bad_words()


async def send_no_nsfw_embed(
    ctx: commands.Context,
    msg: discord.Message,
    _: Callable[[str], str]
) -> None:
    bad = "**" + _("Bad queries prohibited in safe channels!") + "**"
    fail = _("Report in Meta server if false positive.")
    await msg.edit(content=None,
                   embed=create_embed(ctx, error=True, description=fail,
                                      title=bad, bold_description=False))
    return
# End of send_no_nsfw_embed()


param_type = dict[str, Union[int, str]]
json_type = dict[str, Union[str, dict[str, dict[str,
                                                Union[int, str, param_type]]]]]


class WikipediaInvalidResponse(RuntimeError):
    """When we don't get 200 from Wikipedia."""
    pass
# End of WikipediaInvalidResponse class.


async def get_wiki_response(
    ctx: commands.Context,
    lang: str,
    params: param_type,
    msg: discord.Message,
    _: Callable[[str], str]
) -> json_type:
    """
    Get response from Wikipedia API.
    `lang` is the language parameter. Example: `en` = English; `hi` = Hindi;
    `gu` = Gujarati; `kn` = Kannada.
    """
    url = f"https://{lang}.wikipedia.org/w/api.php"  # API URL
    headers = {"User-Agent": "Aaptaha Discord Bot"}

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params,
                                   headers=headers) as resp:
                if resp.status == 200:
                    return (await resp.json())
                else:
                    raise WikipediaInvalidResponse(f"{resp.status} "
                                                   f"{resp.reason}")

    except Exception as e:
        fail = _("Problem fetching data from Wikipedia!")
        fail += "\n```\n" + str(e) + "\n```"
        await msg.edit(
            content=None,
            embed=create_embed(ctx, error=True, description=fail)
        )

        # The error is shown above, so the commands just stop on this
        raise WikipediaInvalidResponse(str(e)) from e
# End of get_wiki_response()


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.member)
@commands.command(
    name="wiki",
    description=("Search for an article on Wikipedia.\n\nUse: /aa wiki <query>"
                 "\nCooldown: 10 seconds"),
    brief="Search Wikipedia",
    aliases=[
        "wikipedia", "encyclopaedia", "विकि", "विकिपीडिया", "विश्वकोश",
        "વિકિ", "વિકિપીડિયા", "વિશ્વકોશ",
        "ವಿಕಿ", "ವಿಕಿಪೀಡಿಯ", "ವಿಶ್ವಕೋಶ"
    ]
)
@commands.guild_only()
# Command definition starts
async def wiki(
    self, ctx: commands.Context,
    *, search_query: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    if search_query is None:
        fail = _("What to search, {fool}? Specify it, can't search nothing!")
        fail = fail.format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Send emoji to show bot is working (As it may take a moment for final o/p)
    # Lag is observed after moving hosting server to India from US.
    if (ctx.channel.permissions_for(ctx.guild.me).external_emojis
            and (emoji := self.bot.get_emoji(836509155387768902)) is not None):
        msg = await ctx.send(emoji)
    else:
        msg = await ctx.send("🔍 " + _("Searching Wikipedia..."))

    # Check if search_query is NSFW and if the channel allows it
    if not ctx.channel.is_nsfw() and text_has_bad_words(search_query):
        await send_no_nsfw_embed(ctx, msg, _)
        return

    # Search the Wikipedia of the language, like hi.wikipedia.org for Hindi.
    lang = language_of(ctx).split("_")[0]
    native_search = lang != "en"

    search_params = {
        "search": search_query,
        "action": "opensearch",
        "limit": 1,
        "redirects": "resolve",
        "format": "json"
    }
    try:
        result = await get_wiki_response(ctx, lang, search_params, msg, _)
    except WikipediaInvalidResponse:
        return

    # `result` has the structure:
    # 0: str of search term
    # 1: List containing str of article's title
    # 2: A list with empty string (https://phabricator.wikimedia.org/T241437)
    # 3: List containing str of the link to the Wikipedia article

    if not result[1] and not result[3]:  # Empty list
        fail = _("Unable to find `{search_query}` on Wikipedia. Be specific.")
        fail = fail.format(search_query=search_query)
        await msg.edit(content=None,
                       embed=create_embed(ctx, error=True, description=fail))
        return

    art_title = result[1][0]
    art_link = result[3][0]

    # Return if article title is NSFW, and channel is not
    if not ctx.channel.is_nsfw() and text_has_bad_words(art_title):
        await send_no_nsfw_embed(ctx, msg, _)
        return

    # Check the intro paragraph (Refer to Mediawiki API for terms)
    intro_params = {
        "titles": art_title,
        "action": "query",
        "format": "json",
        "prop": "extracts|pageimages",
        "exintro": 1,
        "explaintext": 1,
        "piprop": "thumbnail",
        "pithumbsize": 1024,
        "pilicense": "any"
    }
    try:
        intro = await get_wiki_response(ctx, lang, intro_params, msg, _)
    except WikipediaInvalidResponse:
        return

    # Intro result is of the following form
    # {
    #     "batchcomplete": "",
    #     "continue": {...},
    #     "query": {
    #         "pages": {
    #             "14533": {
    #                 "pageid": 14533,
    #                 "ns": 0,
    #                 "title": "India",
    #                 "extract": THE STUFF WE NEED TO CHECK FOR NSFW,
    #                 "thumbnail": {
    #                     "source": LINK OF ARTICLE'S PHOTO,
    #                     "width": 1024,
    #                     "height": 683
    #                 }
    #             }
    #         }
    #     }
    # }

    page_id = next(iter(intro["query"]["pages"]))  # We have only 1 page
    page_dict = intro["query"]["pages"][page_id]
    extract = page_dict["extract"]

    # Return if NSFW found in the extract, and channel isn't NSFW
    if not ctx.channel.is_nsfw() and text_has_bad_words(extract):
        await send_no_nsfw_embed(ctx, msg, _)
        return

    if native_search:
        # We don't have Indic script filtering, so check if English
        # version is available by getting the English link and then parsing
        # it.
        en_link_params = {
            "titles": art_title,
            "action": "query",
            "format": "json",
            "prop": "langlinks",
            "llcontinue": page_id + "|en"
        }
        try:
            resp = await get_wiki_response(ctx, lang, en_link_params, msg, _)
        except WikipediaInvalidResponse:
            return

        # Example of response for सुश्रुत:
        # {
        #     "continue": {...},
        #     "query": {
        #         "pages": {
        #             "11480": {
        #                 "pageid": 11480,
        #                 "ns": 0,
        #                 "title": "सुश्रुत",
        #                 "langlinks": [
        #                     {"lang": "en", "*": "Sushruta"},
        #                     ...
        #                 ]  <----- End of LIST of dicts.
        #             }
        #         }
        #     }
        # }

        if (
            "langlinks" in (lang_dict := resp["query"]["pages"][page_id])
            and lang_dict["langlinks"][0]["lang"] == "en"
        ):
            en_title = lang_dict["langlinks"][0]["*"]

            # Check for NSFW content in the title
            if not ctx.channel.is_nsfw() and text_has_bad_words(en_title):
                await send_no_nsfw_embed(ctx, msg, _)
                return

            # Fetch the article and check for NSFW content in the extract
            en_intro_params = {
                "titles": en_title,
                "action": "query",
                "format": "json",
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
            }
            try:
                en_intro = await get_wiki_response(ctx, "en", en_intro_params,
                                                   msg, _)
            except WikipediaInvalidResponse:
                return

            en_page_id = next(iter(en_intro["query"]["pages"]))
            en_extract = en_intro["query"]["pages"][en_page_id]["extract"]

            # Return if NSFW found in the extract, and channel isn't NSFW
            if not ctx.channel.is_nsfw() and text_has_bad_words(en_extract):
                await send_no_nsfw_embed(ctx, msg, _)
                return
        # End of if
    # End of if block which triggers only in case of Hindi query

    para = extract.split("\n")[0]  # The first paragraph only

    wiki = create_embed(
        ctx, title=("__**" + page_dict["title"] + "**__"),
        description=(para[:1500] + ("..." if len(para) > 1500 else "")),
        image=(page_dict["thumbnail"]["source"]
               if "thumbnail" in page_dict else None)
    )
    await msg.edit(content=url_unquote(art_link), embed=wiki)
# End of wiki()


# End of file
