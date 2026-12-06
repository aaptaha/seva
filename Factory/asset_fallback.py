"""
Copyright (C) 2026  Gouenji Shuuya <aaptaha@gmail.com>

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

# Temporary: links to the assets on Discord's CDN, used instead of their
# GitHub links (see asset_url.py) while the files aren't on GitHub. Remove an
# entry once its file is in the repo and pushed, and this file (with its
# import in asset_url.py) once all are.


###############################################################################


# Where the assets were uploaded on Discord, as attachments.
CDN = "https://cdn.discordapp.com/attachments/"

# Paths of the files in the repo, and their links on Discord's CDN.
CDN_LINKS = {
    # Aaptaha cog ("aaptaha-cog" channel of the Assets category)
    "Cogs/Aaptaha/Assets/namaste.png":
        CDN + "757134158584610857/757134970790740009/namaste.png",

    # Economy cog ("economy-cog" channel)
    "Cogs/Economy/Leaderboard/Assets/coin_tower.png":
        CDN + "713041409199964172/871680459300560946/coin_tower.png",
    "Cogs/Economy/Daily/Assets/money.png":
        CDN + "713041409199964172/776052386132918282/money.png",
    "Cogs/Economy/Balance/Assets/sonu.png":
        CDN + "713041409199964172/776063041099399208/sonu.png",

    # Fun cog ("fun-cog" channel)
    "Cogs/Fun/Betflip/Assets/toss.gif":
        CDN + "871285323487916083/871285635481219082/toss.gif",
    "Cogs/Fun/Betflip/Assets/heads.png":
        CDN + "871285323487916083/871285713361063966/heads.png",
    "Cogs/Fun/Betflip/Assets/tails.png":
        CDN + "871285323487916083/871285839907405834/tails.png",
    "Cogs/Fun/Betroll/Assets/chausar.gif":
        CDN + "871285323487916083/871285914859610112/chausar.gif",
    "Cogs/Fun/Betroll/Assets/shakuni_happy.png":
        CDN + "871285323487916083/871285959323439154/shakuni_happy.png",
    "Cogs/Fun/Betroll/Assets/shakuni_sad.png":
        CDN + "871285323487916083/871286028852396052/shakuni_sad.png",
    "Cogs/Fun/Debate/Assets/debate.png":
        CDN + "871285323487916083/948818674536554546/debate.png",

    # Moderation cog ("moderation-cog" channel)
    "Cogs/Moderation/Ban/Assets/ban.gif":
        CDN + "713039112457814036/900362563055915038/ban.gif",
    "Cogs/Moderation/Mute/Assets/bhutia_happy.png":
        CDN + "713039112457814036/901054591406313602/bhutia_happy.png",
    "Cogs/Moderation/Kick/Assets/kick.gif":
        CDN + "713039112457814036/842726646552985600/kick.gif",
    "Cogs/Moderation/Ban/Assets/pre_ban.png":
        CDN + "713039112457814036/900362573617197126/pre_ban.png",
    "Cogs/Moderation/Mute/Assets/rashmika_shhh.png":
        CDN + "713039112457814036/901413572695973890/rashmika_shhh.png",

    # Utility cog ("utility-cog" channel)
    "Cogs/Utility/Maths/Assets/maths_solved.png":
        CDN + "713039140962304090/724270055478525982/maths_solved.png",
    "Cogs/Utility/Maths/Assets/maths_error.png":
        CDN + "713039140962304090/724270013879681044/maths_error.png",

    # Thumbnails of error embeds (create_embed())
    "Factory/Assets/aayehaaye.png":
        CDN + "775716432302047253/775716754256691220/aayehaaye.png",
    "Factory/Assets/bhai.png":
        CDN + "775716432302047253/775716746136256592/bhai.png",
    "Factory/Assets/disappointed.png":
        CDN + "775716432302047253/775716734115643433/disappointed.png",
    "Factory/Assets/doge.png":
        CDN + "775716432302047253/775716726645456946/doge.png",
    "Factory/Assets/gadbad.png":
        CDN + "775716432302047253/775716705908293662/gadbad.png",
    "Factory/Assets/hurrphurr.png":
        CDN + "775716432302047253/775716692688371712/hurrphurr.png",
    "Factory/Assets/karlo.png":
        CDN + "775716432302047253/775716678049988658/karlo.png",
    "Factory/Assets/modi.png":
        CDN + "775716432302047253/775716603391770634/modi.png",
    "Factory/Assets/offo.png":
        CDN + "775716432302047253/775716625633902592/offo.png",
    "Factory/Assets/raga.png":
        CDN + "775716432302047253/775716613320081408/raga.png",
    "Factory/Assets/shaktimaan.png":
        CDN + "775716432302047253/776062091869552640/shaktimaan.png",

    # Thumbnail of the message on joining a server
    "Aaptaha/Events/OnGuildJoin/Assets/on_guild_join_msg.gif":
        CDN + "757123167138349156/757124374531801148/on_guild_join_msg.gif",
}


###############################################################################


# End of file
