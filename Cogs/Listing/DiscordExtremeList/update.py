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
import sys

# Import external dependencies
import aiohttp


async def discord_extreme_list_dot_xyz_update(self) -> None:
    """For sending latest data to discordextremelist.xyz"""
    # Check if the token variable exists
    if not hasattr(self, "TOKEN_DISCORD_EXTREME_LIST"):
        return

    bot_id = self.bot.user.id
    url = f"https://api.discordextremelist.xyz/v2/bot/{bot_id}/stats"

    header = {"Content-Type": "application/json",
              "Authorization": self.TOKEN_DISCORD_EXTREME_LIST}

    params = {"guildCount": self.guild_count}

    # Now send the data
    try:
        async with aiohttp.ClientSession(headers=header) as session:
            async with session.post(url, json=params) as resp:
                if resp.status != 200:
                    print(f"{resp.status} for discordextremelist.xyz POST req",
                          file=sys.stderr)
                    if "html" in resp.content_type:
                        print("Sent an HTML content.", file=sys.stderr)
                    elif response := await resp.text():
                        print(response, file=sys.stderr)
                else:
                    response = await resp.json()
                    if not response or response["error"]:
                        print("Unsuccessful POST to discordextremelist.xyz",
                              file=sys.stderr)
    except Exception as e:
        print(e, file=sys.stderr)
# End of discord_extreme_list_dot_xyz_update()


# End of file
