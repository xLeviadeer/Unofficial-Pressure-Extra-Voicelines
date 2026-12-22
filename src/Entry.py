from enum import Enum, auto
import time
import threading
import msvcrt
import tempfile
from sys import exit

from watchdog.observers import Observer
from xLPyBasics.PathAPI import (
    Path,
    PathHandler
)
from xLPyBasics.ConsoleAPI import LoggerRegistry

import EventWatcher
import Core as Core
from Sounds import (
    init as init_sounds,
    ROBLOX_TEMP_SOUNDS_DIR,
)
from Core import (
    init as init_core,
    LogChannel
)
from ModeManager import init as init_modes
import SoundInterface
from LogWatcher import LogWatcher

try: import Copier
except: import Mock_Copier as Copier

# run modes
class Mode(Enum):
    Copier = auto()
    Identifier = auto()
    CopierIdentifier = auto()
    Create = auto()
    Gains = auto()

def _start_copier() -> None:
    # initalize pathing
    Copier.init()

    # create obsevrer, and shedule it to watch for changes
    observer = Observer()
    observer.schedule(Copier.FileCopyEventHandler(), ROBLOX_TEMP_SOUNDS_DIR.get())
    LoggerRegistry.log_at(LogChannel.Log, "starting copier thread")
    observer.start()

    # sleep, waiting for changes
    try:
        while True:
            time.sleep(1)
    finally:
        observer.stop()
        observer.join()
        LoggerRegistry.log_at(LogChannel.Log, "ended copier thread")

def _start_sound_identifier() -> None:
    # create observer, and shedule it to watch for changes
    observer = Observer()
    observer.schedule(EventWatcher.EventIdentifier(), ROBLOX_TEMP_SOUNDS_DIR.get())
    LoggerRegistry.log_at(LogChannel.Log, "starting sound identifier thread")
    observer.start()

    # sleep, waiting for changes
    try:
        while True:
            time.sleep(1)
    finally:
        observer.stop()
        observer.join()
        LoggerRegistry.log_at(LogChannel.Log, "stopped sound identifier thread")

def _start_log_identifier() -> None:
    # create logger & start
    watcher = LogWatcher()
    LoggerRegistry.log_at(LogChannel.Log, "starting log identifier thread")
    watcher.start()

    # sleep, waitnig for end
    try:
        while True:
            time.sleep(LogWatcher.POLLING_DELAY_SECONDS)
    finally:
        LoggerRegistry.log_at(LogChannel.Log, "stopped log identifier thread")

def launch(mode: Mode) -> None:
    # lock the program from running multiple times
    lock = PathHandler(Path("pressure_voicelines.lock", prepension=tempfile.gettempdir()))
    try:
        lock_file = lock.open("w")
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except (OSError): # close if already open
        print("closed early")
        exit(0)

    # initialize
    init_core()
    init_sounds()
    init_modes()
    
    # switch over possible modes
    match mode:
        case Mode.Copier:
            _start_copier()

        case Mode.Identifier:
            # define threads
            threads = [
                threading.Thread(target=_start_sound_identifier, daemon=True),
                threading.Thread(target=_start_log_identifier, daemon=True)
            ]
            for thread in threads: thread.start() # start threads
            SoundInterface.launch() # show audio slider (blocks thread)
            for thread in threads: thread.join() # wait for threads to finish

        case Mode.Create:
            Copier.dump_signatures()

        case Mode.CopierIdentifier:
            # define threads
            threads = [
                threading.Thread(target=_start_copier, daemon=True),
                threading.Thread(target=_start_sound_identifier, daemon=True),
                threading.Thread(target=_start_log_identifier, daemon=True)
            ]
            for thread in threads: thread.start() # start threads
            SoundInterface.launch() # show audio slider (blocks thread)
            for thread in threads: thread.join() # wait for threads to finish

        case Mode.Gains: 
            Copier.apply_gains()

        case _: 
            raise ValueError("mode was not a valid mode")
        
    