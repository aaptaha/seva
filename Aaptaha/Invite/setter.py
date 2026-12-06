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

# Import discord.py stuff
import discord


def set_invite_link(self) -> None:
    """
    Set bot's invite link.

    Didn't initialise at start since the Bot object might not have
    connected to Discord, so bot's user ID would be unavailable.
    """
    # Set permissions bot will be granted
    perms = discord.Permissions(
        manage_roles=True,
        kick_members=True,
        ban_members=True,
        manage_emojis=True,
        view_audit_log=True,
        view_channel=True,  # Alias for read_messages, seems better name
        send_messages=True,
        manage_messages=True,
        embed_links=True,
        attach_files=True,
        read_message_history=True,
        add_reactions=True,
        use_external_emojis=True
    )

    scopes = ("bot", "applications.commands")  # For slash commands
    vote = "https://top.gg/bot/583897295267954697/vote"  # Redirect to voting

    self._invite_link = discord.utils.oauth_url(
        self.user.id, scopes=scopes, permissions=perms, redirect_uri=vote
    )
# End of set_invite_link()


# End of file
