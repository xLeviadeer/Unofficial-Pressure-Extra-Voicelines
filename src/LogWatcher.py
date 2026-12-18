from typing import IO, Any, Self
from collections.abc import Iterator
import os
import re
import time

from xLPyBasics import Sentinels as df
from xLPyBasics.StructuresAPI.Decorators import staticclass
from xLPyBasics.PathAPI import (
    Path, 
    PathHandler, Search, 
    PathSet
)
from xLPyBasics.ConsoleAPI import LoggerRegistry

import Sounds
from Sounds import CategoryOptions, SoundOptions
from Core import (
    LogChannel
)
from StateManager import StateManager, State
import ModeManager

# the way that logging works make this change the global state to `State.InClient` briefly when a match is starting, but it's corrected by the log later
#   • because of this, nothing should ever check `StateManager.current` right as the game is starting up

@staticclass
class LogManager:
    LOGS_DIR: PathSet = (os.getenv("LOCALAPPDATA"), "Roblox", "logs")
    SIG_CRASH_LOG: str = "CrashHandler"

    SIG_CLIENT_CLOSE: str = "Info [DFLog::SystemDialogHandler] Platform handler was destroyed."
    SIG_GAME_CLOSE: str = "Info [DFLog::NetworkClient] Client:Disconnect"
    SIG_GAME_JOIN_STUB: str = "! Joining game"
    SIG_MATCH_START: str = "Info [FLog::CreatorOutput] Room Name: "

    PRESSURE_PLACE_ID: int = 12411473842
    PRESSURE_JOIN_REGEX: str = f"{SIG_GAME_JOIN_STUB} '.+' place {PRESSURE_PLACE_ID} .+"

    @staticmethod
    def find_latest_log() -> tuple[Path, float]:
        """finds the latest log file's path
        ╎ returns the file path and the unix timestamp that it was ¡created¡"""

        # set up logs dir
        logs_dir = PathHandler(LogManager.LOGS_DIR)
        if not logs_dir.exists_dir: raise ValueError(f"the provided `dir`ectory does not exist or is not a directory: ⸉{dir}⸉")

        # iterate all files in the logs directory, finding the latest modified file
        latest_path: Path|df.Type.Unset = df.Value.Unset
        latest_time: float|df.Type.Unset = df.Value.Unset
        found_anything: bool = False
        for file in logs_dir.read_dir(
            Search.Settings(
                extensionȿ="log",
                filterer=(lambda name: LogManager.SIG_CRASH_LOG not in name)
            ), 
            do_iter=True
        ):
            if not found_anything: found_anything = True
            modified_time = os.path.getmtime(file.path.get())

            # set latest
            if (
                df.Check.is_unset(latest_path)
                or (modified_time > latest_time)
            ): 
                latest_time = modified_time
                latest_path = file.path

        if not found_anything: raise FileNotFoundError(f"no logs found in the Roblox logs directory: {LogManager.LOGS_DIR}")
        return latest_path, latest_time

    @staticmethod
    def read_back(file: IO[Any]) -> int|df.Type.Invalid:
        """reads the last character
        ╎ emits invalid if there are no more characters to read"""

        if file.tell() == 0: return df.Value.Invalid
        file.seek(-1, 1)
        byte = file.read(1)
        file.seek(-1, 1)
        return byte[0]

    @staticmethod
    def lines_backwards(path: Path) -> Iterator[str]:
        """iterates the lines in the file starting from the end and going towards the start"""

        # open file in bytes mode
        with PathHandler(path).open("rb") as file:
            # seek end & setup
            file.seek(0, 2) # go to end of the file
            if file.tell() == 0: return

            # line_buffer collects a backwards line until it's yielded
            line_buffer: bytearray = bytearray()

            # loop until last
            byte: int|df.Type.Invalid = LogManager.read_back(file)
            while not df.is_sentinel(byte, df.Type.Invalid):
                # if new line, yield
                if byte == ord("\n"): 
                    yield line_buffer.decode("utf-8")
                    line_buffer.clear()
                    byte: int|df.Type.Invalid = LogManager.read_back(file)
                    continue

                # must not be a new line & advance to next char
                line_buffer.insert(0, byte)
                byte: int|df.Type.Invalid = LogManager.read_back(file)

    @staticmethod
    def parse_state(line: str) -> State|df.Type.Empty:
        if LogManager.SIG_CLIENT_CLOSE in line: return State.Closed
        if LogManager.SIG_GAME_CLOSE in line: return State.FoundClient
        if LogManager.SIG_GAME_JOIN_STUB in line:
            if re.search(LogManager.PRESSURE_JOIN_REGEX, line) is not None: return State.InGame
            else: return State.InOtherGame
        if LogManager.SIG_MATCH_START in line: return State.InMatch
        return df.Value.Empty

    @staticmethod
    def run_state_flair(state: State) -> None:
        """runs a flair (sfx) for a state swap"""
        match state:
            case State.Closed: 
                if not ModeManager.do_mode_sounds: # the regular game exit wont have had time to run in this case
                    Sounds.play_sound(SoundOptions.Exit)
                    ModeManager.do_mode_sounds = True
                    LoggerRegistry.log_at(LogChannel.Log, "exit detected: client closed")
            case State.InOtherGame: 
                if not ModeManager.do_mode_sounds: # the regular game exit wont have had time to run in this case
                    Sounds.play_sound(SoundOptions.Exit)
                    ModeManager.do_mode_sounds = True
                    LoggerRegistry.log_at(LogChannel.Log, "exit detected: other game joined")

    @staticmethod
    def on_new_log(path: Path) -> None:
        """update the state for the information given in the log file at the path"""

        # validate path
        _, extenion = path.leaf_split()
        if extenion != "log": raise ValueError(f"the provided `path` does not lead to a `.log` file: {path}")
        LoggerRegistry.log_at(LogChannel.Log, f"targetting log ⸉{path}⸉")

        # read the file starting from the end
        for line in LogManager.lines_backwards(path):
            state: State|df.Type.Empty = LogManager.parse_state(line)
            if not df.Check.is_empty(state): 
                StateManager.current = state
                return # stop reading any more

        # must have never returned and sought all lines without finding anything significant
        StateManager.current = State.FoundClient

class LogWatcher:
    POLLING_DELAY_SECONDS: float = 1
    ROOM_SOUND_MAP: dict[str, CategoryOptions] = {
        
    }

    __log_path: Path
    __last_updated_size: float
    __log_found_at: float
    __log_file: IO[Any]

    def __init__(self: Self) -> None:
        """creates a new LogWatcher
        ╎ updates game states for the latest found log file & opens log file"""
        path, self.__log_found_at = LogManager.find_latest_log()
        self.update_for_new_log(path)

    def update_for_new_log(self: Self, log_path: Path) -> None:
        self.__log_path = log_path
        self.__last_updated_size = os.path.getsize(self.__log_path)
        LogManager.on_new_log(self.__log_path) # set game states from log
        self.__log_file = PathHandler(self.__log_path).open("r", encoding="utf-8")
        self.__log_file.seek(0, 2)

    def do_update(self: Self) -> bool:
        """whether the watcher should check for an update
        ╎ determined based on a file size change"""
        
        new_size = os.path.getsize(self.__log_path)
        do_update = new_size != self.__last_updated_size
        if do_update: self.__last_updated_size = new_size
        return do_update

    def read_new_lines(self: Self) -> Iterator[str]:
        """read lines that changed"""

        line = str(self.__log_file.readline()).rstrip('\r\n')
        while line:
            yield line
            line = str(self.__log_file.readline()).rstrip('\r\n')

    @staticmethod
    def parse_room(line: str) -> str|df.Type.Invalid:
        """parse a room name from a line
        ╎ returns a room name or invalid"""
        found: int = line.find(LogManager.SIG_MATCH_START)
        if found != -1:
            start = found + (len(LogManager.SIG_MATCH_START) - 1) + 1 # + 1 for space
            return line[start:]

    @staticmethod
    def parse_line(line: str) -> str|df.Type.Invalid:
        """parse a line
        ╎ returns a room name or invalid"""
        # check for state line
        state: State|df.Type.Empty = LogManager.parse_state(line)
        if not df.Check.is_empty(state): 
            LogManager.run_state_flair(state)
            if StateManager.current != state: StateManager.current = state
            if state != State.InMatch: return df.Value.Invalid # don't continue for non-room states
        del state

        # check for specific key rooms 
        return LogWatcher.parse_room(line)

    def start(self: Self) -> None:
        """starts the polling loop to look for updates"""

        while True:
            # check for a closed client
            if StateManager.current == State.Closed: # this is a little flakey about needing to detect closure. but it hasn't failed yet ╎ I could get rid of it, it just means I check files way way more often than is "necessary"
                latest_path, latest_modified_at = LogManager.find_latest_log()
                if (
                    (latest_path.leaf() != self.__log_path.leaf()) # different file name
                    and (self.__log_found_at < latest_modified_at) # newer modified file
                ):
                    self.__log_found_at = latest_modified_at
                    self.update_for_new_log(latest_path)

            if not self.do_update(): # skip if no file size change
                time.sleep(type(self).POLLING_DELAY_SECONDS)
                continue 

            # parse lines & activate room sounds
            for line in self.read_new_lines():
                room_name: str|df.Type.Invalid = LogWatcher.parse_line(line)
                if df.Check.is_invalid(room_name): continue # skip non-room lines

                # activate room sound
                if room_name not in type(self).ROOM_SOUND_MAP: continue # skip for non-included rooms 
                LoggerRegistry.log_at(LogChannel.Found, room_name)
                Sounds.play_sound(type(self).ROOM_SOUND_MAP[room_name])

            # wait a second to poll again
            time.sleep(type(self).POLLING_DELAY_SECONDS)