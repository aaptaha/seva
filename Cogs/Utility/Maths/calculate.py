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

# File name isn't maths to avoid confusion with math library

# Import standard library dependencies
import re

# Import external dependencies
import cexprtk

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed, shorten
from Factory.gujarati import numerals_to_gujarati
from Factory.hindi import numerals_to_devanagari
from Factory.kannada import numerals_to_kannada
from Factory.translator import anuvaadak


DESCRIPTION_MATH = """
Unsupported: variable equations, code, and special characters not listed below.

Supported operations (NOT listed in precedence):

- Arithmetic operators ```
+, -, *, /, %, ^
```\

- Equalities ```
== or =, <> or !=, <, <=, >, >=
```\

- Boolean operators ```
not, and, or, nand, nor, mand, mor, xor, xnor, &, |
```\

- Bitwise operators ```
shl, shr
```\

- General Functions: ```
abs, avg, ceil, clamp, equal, erf, erfc, exp, expm1, floor, frac, log, log10, \
log1p, log2, logn, max, min, mul, ncdf, nequal, root, round, roundn, sgn, \
sqrt, sum, trunc
```\

- Trigonometric functions ```
acos, acosh, asin, asinh, atan, atanh, atan2, cos, cosh, cot, csc, sec, sin, \
sinc, sinh, tan, tanh, hypot, rad2deg, deg2grad, deg2rad, grad2deg
```
"""


# Command decorators
@commands.command(
    name="maths",
    description=DESCRIPTION_MATH,
    brief="Evaluate mathematical expressions and functions",
    aliases=[
        "=", "calc", "calculate", "expr", "math", "गणित", "गणना",
        "ગણિત", "ગણના", "ગણતરી",
        "ಗಣಿತ", "ಗಣನೆ", "ಲೆಕ್ಕ"
    ]
)
@commands.guild_only()
# Command definition starts
async def ganita(self, ctx: commands.Context, *, expr: str = None) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    if expr is None:
        fail = _("{fool}, what to evaluate? How evaluate nothingness?")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Replace the symbol with the notation used here
    symbols = (("π", "pi"), ("÷", "/"), ("τ", "tau"), ("tau", "2*pi"))
    for symbol in symbols:
        expr = expr.replace(*symbol)

    if not expr.isascii():  # If Indic numerals used, change them.
        expr = numerals_to_devanagari(expr, reverse=True)
        expr = numerals_to_gujarati(expr, reverse=True)
        expr = numerals_to_kannada(expr, reverse=True)

    if not expr.isascii():
        fail = _("Non-ASCII characters (except {syms}) are disallowed.")
        fail = fail.format(syms=", ".join(sym[0] for sym in symbols))
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Create regex to check only allowed functions are used

    regex_match = True

    disallowed_keywords = [
        "break", "case", "continue", "default", "false", "for", "if", "else",
        "ilike", "in", "like", "null", "repeat", "return", "switch", "true",
        "until", "var",  "while"
    ]

    for keyword in disallowed_keywords:
        # Prevent errors for sin, sinh, asin, asinh, min
        if keyword == "in":
            regex = "\\S*" + "[^sSmM]" + keyword + "\\S*"
        else:
            regex = "\\S*" + keyword + "\\S*"

        # Test the expression with regex for the keyword
        if any(re.findall(regex, expr)):
            result = _("Unsupported expression. Check help.")
            regex_match = False
            break

    error = True  # Change this if expression parsed successfully

    if regex_match:
        # Get a dict-like object of constant vars
        # Symbol_Table's args are: (vars, constants, add_constants, funcs)
        sym_table = cexprtk.Symbol_Table({"e": 2.718281828459045},  # math.e
                                         add_constants=True)

        try:
            expr_obj = cexprtk.Expression(expr, sym_table)
            result = str(expr_obj())

        except cexprtk._exceptions.ParseException as e:
            errors = str(e).split(", ")
            error_string = ""

            # From L19215 of exprtk source:
            error_types = ("Syntax Error", "Token Error", "Numeric Error",
                           "Lexer Error", "Symbol Error")

            for error in errors:
                error = error[9:]  # Remove the first "ERRXXX - " part

                for error_type in error_types:  # Remove the type of error part
                    if error_type in error:
                        error = error.replace(error_type, "")

                error_string += error + "\n"

            result = error_string[:-1]

        except Exception as e:
            # Send this in embed, since the error is the result
            result = str(e)

        else:
            error = False

    # Create the embed for sending

    if error:
        title = _("❌ Error(s) encountered")
        thumbnail_file = "maths_error.png"
    else:
        title = _("🔢 Crunched the numbers")
        thumbnail_file = "maths_solved.png"

    output = create_embed(ctx, title=title,
                          thumbnail=asset_url(source=__file__,
                                              path="Assets/" + thumbnail_file))

    # Fields can have at most 1024 characters (6 are for the ```)
    expr = shorten(expr, 1018)
    result = shorten(result, 1018)

    output.add_field(
        name=("**" + _("Expression") + "**"), value=f"```{expr}```",
        inline=False
    )

    if error:
        output.add_field(name=("**" + _("Error(s)") + "**"),
                         value=f"```{result}```")
    else:
        output.add_field(name=("**" + _("Result") + "**"),
                         value=f"```{result}```")

    link = "https://bit.ly/aaptaha"
    desc = _("If you like, please [vote and review me]({link})!")
    output.description = desc.format(link=link)

    await ctx.send(embed=output)
# End of ganita()


# End of file
