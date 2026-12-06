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

# Import standard library dependencies
from pathlib import Path
from typing import Optional
from urllib.parse import quote

# Import the old links of assets, for those not on GitHub yet
from Factory.asset_fallback import CDN_LINKS

# Import the logger for devs, to report missing assets
from Factory.channel_log import channel_log


###############################################################################


# The bot's repo on GitHub, and the branch to link files from. The links work
# once the files are pushed there, and only while the repo is public.
GITHUB_REPO = "aaptaha/seva"
GITHUB_BRANCH = "live"

# Raw links give the file itself, which embeds need (not GitHub's page of it).
RAW_URL = "https://raw.githubusercontent.com/{repo}/{branch}/{path}"

# The repo's root folder (this file is in Factory/).
REPO_ROOT = Path(__file__).resolve().parent.parent


def asset_url(*, source: str, path: str) -> Optional[str]:
    """
    Get the GitHub link to a file in this repo, to use in embeds.

    The path is relative to the folder of `source` (pass `__file__`), so that
    assets can live alongside the code using them, and links still work if
    the folder is renamed. For example, in Cogs/Fun/Betflip/betflip.py:
        asset_url(source=__file__, path="Assets/toss.gif")
    links to Cogs/Fun/Betflip/Assets/toss.gif.

    Files with an old link (in asset_fallback.py) get that link instead,
    as they may not be on GitHub yet.

    Gives None if there's no such file, which leaves the image out of the
    embed, so that the embed is still sent. The missing file is reported in
    the bot's log channel.
    """
    file = (Path(source).resolve().parent / path).resolve()

    # Files outside this repo (like in Anuvaada/) aren't on its GitHub.
    try:
        relative_path = file.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        relative_path = None

    # Use the old link while there is one.
    if relative_path in CDN_LINKS:
        return CDN_LINKS[relative_path]

    # Report a wrong path to the devs (once per run, so that the log channel
    # isn't flooded), and send the embed without the image.
    if relative_path is None or not file.is_file():
        if file not in asset_url.missing:
            asset_url.missing.add(file)
            channel_log.warning(f"No asset at {file} in the repo, so not "
                                f"linking it. Called from {source}")
        return None

    return RAW_URL.format(repo=GITHUB_REPO, branch=GITHUB_BRANCH,
                          path=quote(relative_path))
# End of asset_url()


# Missing assets already reported
asset_url.missing = set()


###############################################################################


# End of file
