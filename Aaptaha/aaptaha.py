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

# Import external dependencies
import aiofiles.os as asyncos
import pendulum

# Import discord.py stuff
import discord
from discord.ext.commands import Bot, Cog, CommandError, Context
from discord.ext.commands.core import (
    get_signature_parameters, unwrap_function
)

# Import checks
from .Checks.whitelist import is_channel_whitelisted
from .Checks.embed_perms import embed_bhej_sakte_hain_kya
from .Checks.text_commands import upsarga_chalega_kya

# Import cooldown backup/restore class functions
from .Cooldown.store_cooldowns import store_cooldowns
from .Cooldown.restore_cooldowns import restore_cooldowns

# Import SQL helper class functions
from .Sql.commit import commit_sql_transaction
from .Sql.execute import execute_sql
from .Sql.execute_many import executemany_sql

# Import SQLite helper class functions
from .Sqlite.close import close_sqlite_conn
from .Sqlite.getter import get_sqlite_conn
from .Sqlite.setter import populate_sqlite_conns

# Import bank helper class functions
from .Bank.open_accounts import open_bank_accounts

# Import other setter class functions
from .Boot.setter import set_boot_time
from .Commands.command_stats_setter import increment_command_stats
from .Commands.help_flag import redirect_help_flag
from .Commands.ran_setter import ran_command
from .Commands.slash_dispatcher import register_slash_commands
from .Commands.success_setter import command_succeeded
from .Invite.setter import set_invite_link

# Import log channel functions
from .Logs.channel_handler import LogChannelHandler
from .Logs.send_log import send_log
from Factory.channel_log import channel_log

# Import the prefixes of each language
from Factory.language import PREFIX_LANGUAGES

# Import other getter class functions
from .Boot.getter import get_boot_time
from .Commands.command_stats_getter import get_command_stats
from .Commands.ran_getter import get_commands_ran
from .Commands.success_getter import get_command_successes
from .Invite.getter import get_invite_link

# Import fun functions
from .Roast.mocking import get_mock_str

# Import events
from .Events.OnCommandError.on_command_error import ye_nahi_chalega
from .Events.OnGuildJoin.on_guild_join import kaaryagrahana
from .Events.OnMemberJoin.on_member_join import swaagat_hai
from .Events.OnMessage.on_message import sandesh_dekho
from .Events.OnReactionAdd.on_reaction_add import pratikriyaa


###############################################################################


class Aaptaha(Bot):
    """
    Subclass of discord.ext.commands.Bot for
        - Handling SQL connections and execution,
        - Custom close cleanup,
        - Storing count of command runs,
        - Storing invite link,
        - Storing command cooldowns periodically and restoring them on start,
        - etc.
    """

    # English, Hindi, Gujarati, and Kannada prefixes. Each decides the
    # language of the replies (see Factory/language.py), and the first one is
    # the default.
    UPSARGA = tuple(PREFIX_LANGUAGES)

    PONGS = discord.AllowedMentions(everyone=False)
    WASSUP = discord.CustomActivity("If you need some /help or a friend, "
                                    "I'll be there for you :3")

    # Intent & cache management.
    NISHCHAY = discord.Intents.default()

    # Enable message and member intent, toiled for this!
    NISHCHAY.message_content = True
    NISHCHAY.members = True

    # Disable useless intents.
    NISHCHAY.integrations = False
    NISHCHAY.webhooks = False
    NISHCHAY.invites = False
    NISHCHAY.voice_states = False
    NISHCHAY.dm_reactions = False
    NISHCHAY.typing = False

    # -------------------------------------------------------------------------

    def __init__(self, boot_time: pendulum.DateTime) -> None:
        super().__init__(
            command_prefix=self.UPSARGA,
            allowed_mentions=self.PONGS,
            activity=self.WASSUP,
            intents=self.NISHCHAY,
            member_cache_flags=discord.MemberCacheFlags.from_intents(
                                                                self.NISHCHAY)
        )

        self._sqlite_conns = {}  # Store sqlite connections
        self._boot_time = None  # Store the time when the bot started
        self._commands_ran = 0  # Store number of commands ran
        self._command_successes = 0  # Store number of successful command run
        self._invite_link = ""  # Store bot's invite link
        self._command_stats = {}  # Store stats {name: invoke_times}

        # Time right now to set for bot's uptime calculation.
        # on_ready() executes everytime the bot connects, so avoiding
        # calculating there.
        self.boot_time = boot_time

        self.add_check(embed_bhej_sakte_hain_kya)

        # After the above, so that it replies only in whitelisted channels.
        self.add_check(upsarga_chalega_kya)

        register_slash_commands(self)

        # Send the messages for devs (like missing assets) in the log channel.
        channel_log.addHandler(LogChannelHandler(self))
    # End of __init__()

    # -------------------------------------------------------------------------

    # Bring into class scope by way of assignment

    is_channel_whitelisted = is_channel_whitelisted

    store_cooldowns = store_cooldowns
    restore_cooldowns = restore_cooldowns

    set_boot_time = set_boot_time
    get_boot_time = get_boot_time

    ran_command = ran_command
    get_commands_ran = get_commands_ran

    command_succeeded = command_succeeded
    get_command_successes = get_command_successes

    increment_command_stats = increment_command_stats
    get_command_stats = get_command_stats

    redirect_help_flag = redirect_help_flag

    send_log = send_log

    set_invite_link = set_invite_link
    get_invite_link = get_invite_link

    populate_sqlite_conns = populate_sqlite_conns
    get_sqlite_conn = get_sqlite_conn

    commit_sql_transaction = commit_sql_transaction
    execute_sql = execute_sql
    executemany_sql = executemany_sql

    open_bank_accounts = open_bank_accounts

    close_sqlite_conn = close_sqlite_conn

    get_mock_str = get_mock_str

    kaaryagrahana = kaaryagrahana
    pratikriyaa = pratikriyaa
    sandesh_dekho = sandesh_dekho
    swaagat_hai = swaagat_hai
    ye_nahi_chalega = ye_nahi_chalega

    # -------------------------------------------------------------------------

    async def add_cog(self, cog: Cog, /, **kwargs) -> None:
        """
        Recompute command.params for module-level command callbacks assigned
        onto Cog classes.

        Most commands in this source code are defined as standalone functions
        `async def fn(self, ctx, ...)` in separate files and attached to a
        Cog via class-attribute assignment (e.g. `ping = spanda`). When
        `@commands.command` runs at import time, `is_inside_class(fn)` checks
        `fn.__qualname__` for a dotted class prefix, sees none, and skips only
        1 parameter (`self`) instead of 2 (`self` and `ctx`). That leaves `ctx`
        in `command.params` as a required argument, causing invocation to fail
        with `MissingRequiredArgument` (silently ignored as `UserInputError`).
        """
        await super().add_cog(cog, **kwargs)

        for command in cog.walk_commands():
            # Commands defined directly inside a Cog (e.g. Help.sahayata)
            # already have a dotted __qualname__ and skip both `self` & `ctx`.
            if discord.utils.is_inside_class(command.callback):
                continue

            # Unwrap any decorators to obtain the module globals needed to
            # resolve type annotations, matching Command.callback.setter.
            unwrap = unwrap_function(command.callback)
            globalns = getattr(unwrap, "__globals__", {})

            # `super().add_cog()` has already bound `command.cog`, so
            # `_parse_arguments` passes `[cog, ctx]`; skip both in `params`.
            command.params = get_signature_parameters(
                command.callback, globalns, skip_parameters=2
            )
    # End of add_cog()

    async def invoke(self, ctx: Context, /) -> None:
        """
        Override for bot.invoke() to show help for commands run with a help
        flag, like `/aa say --help`. Text and slash commands both come here.
        """
        # Change the command to help if asked for, then run it.
        self.redirect_help_flag(ctx)
        await super().invoke(ctx)
    # End of invoke()

    async def setup_hook(self) -> None:
        """Sync slash commands once on login."""
        try:
            await self.tree.sync()
        except Exception as e:
            print(f"Failed to sync slash commands: {e}")
    # End of setup_hook()

    async def start(self, *args, **kwargs) -> None:
        """
        Override for bot.start() to
            - Remove flag files.
            - Load cogs and commands
            - Restore cooldowns
        """
        # Remove flag files.
        for file in (".shutdown", ".restart"):
            try:
                await asyncos.remove(file)
            except FileNotFoundError:
                pass

        # Load cogs
        cogs = [
            "Cogs.Aaptaha.aaptaha_cog",
            "Cogs.Beta.beta_cog",
            "Cogs.Board.board_cog",
            "Cogs.Cryptography.cryptography_cog",
            "Cogs.Economy.economy_cog",
            "Cogs.Emoji.emoji_cog",
            "Cogs.Expression.expression_cog",
            "Cogs.Fun.fun_cog",
            "Cogs.Guild.guild_cog",
            "Cogs.Help.help_cog",  # Custom help cog.
            "Cogs.Listing.listing_cog",
            "Cogs.Moderation.moderation_cog",
            "Cogs.Owner.owner_cog",
            "Cogs.Utility.utility_cog",
        ]

        # Remove default help command. Custom help command cog will be loaded.
        self.remove_command("help")

        for cog in cogs:
            await self.load_extension(cog)

        # Restore cooldowns
        self.restore_cooldowns()

        await super().start(*args, **kwargs)
    # End of start()

    async def close(self) -> None:
        """
        Override for bot.close() to
            - Store cooldowns so they can be restored on next run
            - Handle DB connections (to close them)
        """
        # Store cooldown
        self.store_cooldowns()

        # Close DB connections
        for guild_id in list(self._sqlite_conns.keys()):
            try:
                await self.close_sqlite_conn(guild_id)
            except ValueError as e:
                if str(e) == "no active connection":
                    print(f"No active connection for {guild_id} while "
                          "closing DB connections on bot.close()")
            except Exception as e:
                print(f"For {guild_id}: {e}")
            else:
                print("Nicely ", end="")  # Suppress \n at end for finally
            finally:
                print(f"Handled connection for {guild_id}.")

        # Call the overridden close function
        await super().close()
    # End of close()

    # -------------------------------------------------------------------------

    # Event functions below:

    async def on_ready(self) -> None:
        """Print bot details."""
        print(f"\nLogged in as: {self.user.name} ({self.user.id})")
        print("-" * 79)

        # Set time to check for when calculating uptime later
        self.set_boot_time(self.boot_time)

        # Set invite link
        self.set_invite_link()

        # Make db connections
        await self.populate_sqlite_conns()

        # Set owner id
        self.owner_id = (await self.application_info()).owner.id
    # End of on_ready()

    async def on_message(self, message: discord.Message) -> None:
        await self.sandesh_dekho(message)
    # End of on_message()

    async def on_command(self, ctx: Context) -> None:
        self.ran_command()  # Increment global run counter
        self.increment_command_stats(ctx.command.name)
    # End of on_command()

    async def on_command_error(
        self,
        ctx: Context,
        error: CommandError
    ) -> None:
        await self.ye_nahi_chalega(ctx, error)
    # End of on_command_error()

    async def on_command_completion(
        self,
        ctx: Context
    ) -> None:
        self.command_succeeded()  # Increment global success counter
    # End of on_command_completion()

    async def on_guild_join(self, guild: discord.Guild) -> None:
        await self.kaaryagrahana(guild)
    # End of on_guild_join()

    async def on_member_join(self, member: discord.Member) -> None:
        if not member.bot:
            await self.swaagat_hai(member)
    # End of on_member_join

    async def on_raw_reaction_add(
        self,
        payload: discord.RawReactionActionEvent
    ) -> None:
        # Raw, so that reactions on old messages (not in the cache, like from
        # before a restart) work too. Ignore our own reactions (like the ones
        # on board posts), and the ones outside servers.
        if payload.user_id != self.user.id and payload.guild_id is not None:
            await self.pratikriyaa(payload)
    # End of on_raw_reaction_add()

    # -------------------------------------------------------------------------

# End of Aaptaha class


###############################################################################


# End of file
