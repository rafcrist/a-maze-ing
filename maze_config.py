from typing import Optional

from read_file import read_raw_config
import parser_utils as utils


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
        utils.validate_positive(width, "WIDTH")
        utils.validate_positive(height, "HEIGHT")

        if not output_file.strip():
            raise utils.ConfigError("OUTPUT_FILE value cannot be empty.")

        if entry == exit_pos:
            raise utils.ConfigError(
                f"ENTRY and EXIT coordinates must be distinct, got {entry}."
            )

        for pos_name, pos in [("ENTRY", entry), ("EXIT", exit_pos)]:
            x, y = pos
            if x < 0 or y < 0:
                raise utils.ConfigError(
                    f"{pos_name} coordinates ({x}, {y}) cannot be negative."
                )
            if x >= width or y >= height:
                raise utils.ConfigError(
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

        width = utils.parse_int(
            raw_values["WIDTH"], "WIDTH", line_numbers["WIDTH"]
        )
        height = utils.parse_int(
            raw_values["HEIGHT"], "HEIGHT", line_numbers["HEIGHT"]
        )
        entry = utils.parse_coords(
            raw_values["ENTRY"], "ENTRY", line_numbers["ENTRY"]
        )
        exit_pos = utils.parse_coords(
            raw_values["EXIT"], "EXIT", line_numbers["EXIT"]
        )
        output_file = raw_values["OUTPUT_FILE"]
        perfect = utils.parse_bool(
            raw_values["PERFECT"], "PERFECT", line_numbers["PERFECT"]
        )

        seed: Optional[int] = None
        if "SEED" in raw_values:
            seed = utils.parse_int(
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
        return self.__width

    @property
    def height(self) -> int:
        return self.__height

    @property
    def entry(self) -> tuple[int, int]:
        return self.__entry

    @property
    def exit(self) -> tuple[int, int]:
        return self.__exit

    @property
    def output_file(self) -> str:
        return self.__output_file

    @property
    def perfect(self) -> bool:
        return self.__perfect

    @property
    def seed(self) -> Optional[int]:
        return self.__seed

    def __repr__(self) -> str:
        return (
            f"\n=== MazeConfig ==="
            f"\n width={self._width}"
            f"\n height={self._height}"
            f"\n entry={self._entry}"
            f"\n exit={self._exit}"
            f"\n output_file={self._output_file!r}"
            f"\n perfect={self._perfect}"
            f"\n seed={self._seed}"
        )
