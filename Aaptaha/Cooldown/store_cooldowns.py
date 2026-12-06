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
import pickle
import os


def store_cooldowns(self) -> None:
    """
    Store all command cooldown buckets in a file.
    This is deliberately not async, blocking is desirable here.
    """
    saved_cooldowns = {}  # Store all data in dict

    for command in self.commands:
        if not command._buckets.valid:
            continue

        # Remove from cache those cooldowns which have already completed
        command._buckets._verify_cache_integrity()

        command_cache = {}
        for key, cooldown in command._buckets._cache.items():
            command_cache[key] = {
                "rate": cooldown.rate,
                "per": cooldown.per,
                "window": cooldown._window,
                "tokens": cooldown._tokens,
                "last": cooldown._last,
            }

        saved_cooldowns[command.name] = {
            "rate": command._buckets._cooldown.rate,
            "per": command._buckets._cooldown.per,
            "type": command._buckets.type.value,  # It's an enum
            "cache": command_cache
        }

    # Store the cooldowns in the file
    os.makedirs("./Dattaamshanidhi/Cooldowns", exist_ok=True)
    filename = "./Dattaamshanidhi/Cooldowns/cooldown.pickle"
    with open(filename, "wb") as file:
        pickle.dump(saved_cooldowns, file)
# End of store_cooldowns()


# End of file
