"""Configuration file reader and validator for A-Maze-ing.

The file contains one KEY=VALUE pair per line. Empty lines and lines
starting with '#' are ignored. WIDTH, HEIGHT, ENTRY, EXIT, OUTPUT_FILE and
PERFECT are mandatory; SEED is optional.
"""
import os
from typing import Optional


class ConfigError(Exception):
    """Exception raised for configuration file and validation errors."""


def validate_positive(value: int, key_name: str) -> None:
    """Validate that an integer parameter is strictly positive (> 0)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigError(
            f"{key_name} must be an integer, got {type(value).__name__}"
        )
    if value <= 0:
        raise ConfigError(
            f"{key_name} must be strictly positive (> 0), got {value}"
        )


def parse_int(value: str, key_name: str, line_num: int) -> int:
    """Convert string to int, raising ConfigError on invalid input."""
    try:
        return int(value)
    except ValueError as err:
        raise ConfigError(
            f"Value error on line {line_num} for key '{key_name}': {err}"
        ) from err


def parse_bool(value: str, key_name: str, line_num: int) -> bool:
    """Convert string to boolean, raising ConfigError on invalid input."""
    normalized_value = value.strip().lower()
    if normalized_value == "true":
        return True
    if normalized_value == "false":
        return False
    raise ConfigError(
        f"Value error on line {line_num} for key '{key_name}': "
        f"Invalid boolean value: '{value}' (expected True or False)"
    )


def parse_coords(
    value: str, key_name: str, line_num: int
) -> tuple[int, int]:
    """Convert string 'x,y' to tuple of ints, raising ConfigError on error."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(
            f"Value error on line {line_num} for key '{key_name}': "
            f"Invalid coordinates format: '{value}' (expected x,y)"
        )
    try:
        return (int(parts[0].strip()), int(parts[1].strip()))
    except ValueError as err:
        raise ConfigError(
            f"Value error on line {line_num} for key '{key_name}': "
            f"Invalid coordinate numbers in '{value}': {err}"
        ) from err


REQUIRED_KEYS: list[str] = [
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
]
ALLOWED_KEYS: list[str] = REQUIRED_KEYS + ["SEED"]


def read_raw_config(
    filename: str,
) -> tuple[dict[str, str], dict[str, int]]:
    """Read and validate raw KEY=VALUE entries from a config file."""
    raw_values: dict[str, str] = {}
    line_numbers: dict[str, int] = {}

    try:
        with open(filename, mode="r", encoding="utf-8") as file:
            for line_num, line in enumerate(file, start=1):
                current_line = line.strip()

                if not current_line or current_line.startswith("#"):
                    continue

                if "=" not in current_line:
                    raise ConfigError(
                        f"SyntaxError on line {line_num}: {current_line}"
                    )

                key, value = current_line.split("=", 1)
                current_key = key.strip().upper()
                current_value = value.strip()

                if current_key not in ALLOWED_KEYS:
                    raise ConfigError(
                        f"Invalid key: '{current_key}' on line {line_num}"
                    )

                if current_key in raw_values:
                    raise ConfigError(
                        f"Duplicate key '{current_key}' on line {line_num}"
                    )

                if not current_value:
                    raise ConfigError(
                        f"Empty value for key '{current_key}' "
                        f"on line {line_num}"
                    )

                raw_values[current_key] = current_value
                line_numbers[current_key] = line_num
    except FileNotFoundError:
        raise ConfigError(f"FileError: '{filename}' not found")
    except PermissionError:
        raise ConfigError(f"FileError: '{filename}' permission denied")
    except UnicodeDecodeError:
        raise ConfigError(f"FileError: '{filename}' is not a UTF-8 text file")
    except OSError as err:
        raise ConfigError(f"FileError: '{filename}': {err.strerror}")

    missing_keys: list[str] = []
    for key in REQUIRED_KEYS:
        if key not in raw_values:
            missing_keys.append(key)

    if missing_keys:
        missing_str = ", ".join(missing_keys)
        raise ConfigError(
            f"Missing mandatory configuration keys: {missing_str}"
        )

    return raw_values, line_numbers


class MazeConfig:
    """Validated configuration settings for maze generation."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        output_file: str,
        perfect: bool,
        seed: Optional[int] = None,
    ) -> None:
        """Store the settings after checking values that need no maze.

        Rules that depend on the maze itself (minimum size, overlap with
        the 42 pattern) are validated by MazeGenerator.

        Raises:
            ConfigError: If a value is invalid.
        """
        validate_positive(width, "WIDTH")
        validate_positive(height, "HEIGHT")

        if not output_file.strip():
            raise ConfigError("OUTPUT_FILE value cannot be empty.")

        if (
            "\x00" in output_file
            or output_file.endswith(os.sep)
            or os.path.basename(output_file) in ("", ".", "..")
            or os.path.isdir(output_file)
        ):
            raise ConfigError(
                f"OUTPUT_FILE '{output_file}' is not a valid file path."
            )

        if entry == exit_pos:
            raise ConfigError(
                f"ENTRY and EXIT coordinates must be distinct, got {entry}."
            )

        for pos_name, pos in [("ENTRY", entry), ("EXIT", exit_pos)]:
            x, y = pos
            if x < 0 or y < 0:
                raise ConfigError(
                    f"{pos_name} coordinates ({x}, {y}) cannot be negative."
                )
            if x >= width or y >= height:
                raise ConfigError(
                    f"{pos_name} coordinates ({x}, {y}) exceed maze "
                    f"dimensions (width={width}, height={height})."
                )

        self.__width = width
        self.__height = height
        self.__entry = entry
        self.__exit = exit_pos
        self.__output_file = output_file
        self.__perfect = perfect
        self.__seed = seed

    @classmethod
    def from_file(cls, filename: str) -> "MazeConfig":
        """Factory method that builds a MazeConfig from a config file."""
        raw_values, line_numbers = read_raw_config(filename)

        width = parse_int(
            raw_values["WIDTH"], "WIDTH", line_numbers["WIDTH"]
        )
        height = parse_int(
            raw_values["HEIGHT"], "HEIGHT", line_numbers["HEIGHT"]
        )
        entry = parse_coords(
            raw_values["ENTRY"], "ENTRY", line_numbers["ENTRY"]
        )
        exit_pos = parse_coords(
            raw_values["EXIT"], "EXIT", line_numbers["EXIT"]
        )
        output_file = raw_values["OUTPUT_FILE"]
        if os.path.abspath(output_file) == os.path.abspath(filename):
            raise ConfigError(
                f"OUTPUT_FILE '{output_file}' would overwrite the "
                f"configuration file."
            )
        perfect = parse_bool(
            raw_values["PERFECT"], "PERFECT", line_numbers["PERFECT"]
        )

        seed: Optional[int] = None
        if "SEED" in raw_values:
            seed = parse_int(
                raw_values["SEED"], "SEED", line_numbers["SEED"]
            )

        return cls(
            width=width,
            height=height,
            entry=entry,
            exit_pos=exit_pos,
            output_file=output_file,
            perfect=perfect,
            seed=seed,
        )

    @property
    def width(self) -> int:
        """Return the maze width."""
        return self.__width

    @property
    def height(self) -> int:
        """Return the maze height."""
        return self.__height

    @property
    def entry(self) -> tuple[int, int]:
        """Return the entry coordinates."""
        return self.__entry

    @property
    def exit(self) -> tuple[int, int]:
        """Return the exit coordinates."""
        return self.__exit

    @property
    def output_file(self) -> str:
        """Return the output file name."""
        return self.__output_file

    @property
    def perfect(self) -> bool:
        """Return True if a perfect maze was requested."""
        return self.__perfect

    @property
    def seed(self) -> Optional[int]:
        """Return the optional random seed."""
        return self.__seed
