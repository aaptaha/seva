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

# Import discord.py stuff
from discord.ext.commands import BucketType, Cooldown, CooldownMapping


def restore_cooldowns(self) -> None:
    """
    Restore all command cooldowns from a file.
    This is deliberately not async, blocking is desirable here.
    """
    if not os.path.isfile("./Dattaamshanidhi/Cooldowns/cooldown.pickle"):
        print("No cooldown files, skipping restore.")
        return

    with open("./Dattaamshanidhi/Cooldowns/cooldown.pickle", "rb") as file:
        saved_cooldowns = pickle.load(file)

    for command in self.commands:
        if command.name not in saved_cooldowns:
            continue

        # Restore cooldown (Make CooldownMapping objects and restore cache)
        command._buckets = CooldownMapping.from_cooldown(
            saved_cooldowns[command.name]["rate"],
            saved_cooldowns[command.name]["per"],
            BucketType(saved_cooldowns[command.name]["type"])
        )   # ^ We are getting BucketType from enum value stored in the dict

        for key, value in saved_cooldowns[command.name]["cache"].items():
            cooldown_obj = Cooldown(value["rate"], value["per"])
            cooldown_obj._window = value["window"]
            cooldown_obj._tokens = value["tokens"]
            cooldown_obj._last = value["last"]
            command._buckets._cache[key] = cooldown_obj  # Save in the dict

        # Remove from cache those cooldowns which have already completed
        command._buckets._verify_cache_integrity()
# End of restore_cooldowns()


# End of file
