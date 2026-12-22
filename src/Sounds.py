from typing import (
    Self,
    Union,
    Iterator,
    Callable
)
from enum import Enum, Flag, auto
import tempfile
import random
from dataclasses import dataclass, KW_ONLY
import threading
import time

import pygame as pg
from xLPyBasics import df
from xLPyBasics.PathAPI import (
    Path,
    PathHandler, Search
)
from xLPyBasics.RandomAPI import (
    RandomChoiceSettings,
    RandomBuffer, Random,
    Choice
)

# ———DATA———

ROBLOX_TEMP_SOUNDS_DIR = Path(tempfile.gettempdir(), "Roblox", "sounds")
SOUND_EXTENSION: str = ".wav"
SOUNDS_PATH: Path = Path("assets", "sounds", prepension=Path.get_meipass(Path.cwd()))
SOUND_SCALE: int = 100

IDENTIFIER_OFFSET = 50_000
IDENTIFICATION_DEPTH = 50
IDENTIFIER_DEPTH = 50
IDENTIFIER_TYPE: str = "int32"

# default sounds options
class SoundOptions(Enum):
    # ShuttingDown = "shutting_down"
    Lobby = "lobby_enter"
    Exit = "exit_game"
    Test1 = "test_sound_1"
    Test2 = "test_sound_2"
    Test3 = "test_sound_3"
    Test4 = "test_sound_4"
    Error = "error"
    AnglerError = "error_angler"
    PinkieError = "error_pinkie"
    EyefestationError = "error_eyefestation"

@dataclass(frozen=True, slots=True)
class VoiceOption:
    name: str
    weight: int
    _: KW_ONLY
    hidden: bool = False

# voice options
class VoiceOptions(Enum):
    Nessa = VoiceOption("Nessa", 4)
    Luc = VoiceOption("Luc", 4)
    Ezra = VoiceOption("Ezra", 2)
    Dundre = VoiceOption("Dundre", 2)
    Mayer = VoiceOption("Joke - Mayer", 2)
    NoobCrusher = VoiceOption("Joke - NoobCrusher", 2)
    GIF = VoiceOption("GIF", 8, hidden=True)
    Rabba = VoiceOption("Rabba", 2, hidden=True)
    Mario = VoiceOption("Mario", 8, hidden=True)

VOICES_DISABLED_BY_DEFAULT = [
    VoiceOptions.Mayer,
    VoiceOptions.NoobCrusher,
    VoiceOptions.GIF,
    VoiceOptions.Rabba,
    VoiceOptions.Mario
]

class Urgency(Flag):
    Critical = auto()
    Announcement = auto()
    Random = auto()

@dataclass(frozen=True, slots=True)
class CategoryOption:
    name: str
    urgency: Urgency
    def __post_init__(self: Self) -> None:
        if len(self.urgency) > 1: raise ValueError("`CategoryOption`'s `urgency` cannot contain more than one `Urgency`")

# category options
class CategoryOptions(Enum):
    Angler = CategoryOption("angler", Urgency.Critical)
    Pinkie = CategoryOption("pinkie", Urgency.Critical)
    Searchlights = CategoryOption("searchlights", Urgency.Announcement)
    Abomination = CategoryOption("abomination", Urgency.Announcement)
    Firewall = CategoryOption("firewall", Urgency.Announcement)
    Eyefestation1 = CategoryOption("eyefestation1", Urgency.Critical)
    Eyefestation2 = CategoryOption("eyefestation2", Urgency.Critical)
    Eyefestation3 = CategoryOption("eyefestation3", Urgency.Critical)
    Enragement2 = CategoryOption("enragement2", Urgency.Critical)
    Enragement3 = CategoryOption("enragement3", Urgency.Critical)
    Enter = CategoryOption("enter", Urgency.Announcement)
    Crystal = CategoryOption("crystal", Urgency.Critical)
    OxygenGardens = CategoryOption("gardens", Urgency.Announcement)
    Dredge = CategoryOption("dredge", Urgency.Announcement)
    NaviRoom = CategoryOption("navi", Urgency.Announcement)
    Ghost = CategoryOption("ghost", Urgency.Announcement)
    Death = CategoryOption("death", Urgency.Critical)
    Startup = CategoryOption("startup", Urgency.Random)
    Random = CategoryOption("random", Urgency.Random)

# voice storage for sounds
class Voice:
    def __init__(self: Self, voice: VoiceOptions):
        self.is_enabled: bool = True
        self.path = SOUNDS_PATH.appended(voice.value.name)
        self.categories: dict[CategoryOptions, RandomBuffer[pg.mixer.Sound]] = {}

@dataclass(slots=True)
class Volume:
    percent: float # percentage of the master volume to use
    @property
    def is_lowered(self: Self) -> bool: return self.percent < 1

type SoundKey = SoundOptions|tuple[VoiceOptions, CategoryOptions]

sounds: dict[SoundOptions, pg.mixer.Sound]|df.Type.Unset = df.Value.Unset
voices: dict[VoiceOptions, Voice]|df.Type.Unset = df.Value.Unset

master_volume: float = 1.0
volume_level: dict[Urgency, Volume] = {urgency: Volume(1.0) for urgency in tuple(Urgency)}
playing_sounds: dict[Urgency, dict[SoundKey, pg.mixer.Channel]] = {urgency: {} for urgency in tuple(Urgency)}
playing_sounds_lock = threading.Lock()

do_test_sound = True
test_sound_locked = 0

# ———METHODS———

def read_sound(path: Path) -> pg.mixer.Sound: 
    return pg.mixer.Sound(path.get())

def for_each_sound(
    on_sound: Callable[[SoundOptions, Path], None]|df.Type.Unset = df.Value.Unset,
    on_voice: Callable[[VoiceOptions, Voice], None]|df.Type.Unset = df.Value.Unset,
    on_category: Callable[[VoiceOptions, CategoryOptions, Voice, Path], None]|df.Type.Unset = df.Value.Unset
) -> None:
    # ║ defaults
    for sound_opt in SoundOptions:
        curr_loc = PathHandler(SOUNDS_PATH.tempp(sound_opt.value, extension=SOUND_EXTENSION))
        if curr_loc.exists_dir: continue
        if not df.Check.is_unset(on_sound): on_sound(sound_opt, curr_loc.path)

    # ║ voices
    for voice_opt in VoiceOptions:
        curr_voice = Voice(voice_opt)
        if not df.Check.is_unset(on_voice): on_voice(voice_opt, curr_voice)

        # for every category
        for cat_opt in CategoryOptions:
            curr_loc = PathHandler(curr_voice.path.appended(cat_opt.value.name))
            if not curr_loc.exists_dir: continue

            # for every sound file in the curr path
            for file in curr_loc.read_dir(
                Search.Settings(
                    extensionȿ=SOUND_EXTENSION
                ),
                do_iter=True
            ):
                if not df.Check.is_unset(on_category): on_category(voice_opt, cat_opt, curr_voice, file.path)

_was_inited: bool = False
def init() -> None:
    global _was_inited
    global sounds, voices

    # don't init twice
    if _was_inited: raise RuntimeError("cannot initialize twice")
    _was_inited = True

    # check that roblox directory exists
    if not PathHandler(ROBLOX_TEMP_SOUNDS_DIR).exists_dir:
        from PySide6.QtWidgets import QApplication, QMessageBox
        QMessageBox.information(None, "No Roblox", "roblox is not installed on this machine or a game has not yet been opened with it ⇒ install roblox and open a game")
        QApplication.instance().quit()

    # read sounds
    sounds = {}
    voices = {}
    def on_sound(opt: SoundOptions, path: Path) -> None:
        sounds[opt] = read_sound(path) # create sound
    def on_voice(opt: VoiceOptions, voice: Voice) -> None:
        voices[opt] = voice # create voice
    def on_category(voice_opt: VoiceOptions, cat_opt: CategoryOptions, voice: Voice, path: Path) -> None:
        # use temporary list format (incorrect typing)
        if (cat_opt not in voice.categories.keys()): voice.categories[cat_opt] = [] # create category if needed
        voice.categories[cat_opt].append(read_sound(path)) # create voice + category sound 
    for_each_sound(on_sound, on_voice, on_category)

    # adjust buffer sizes & set in `RandomBuffer`
    BUFFER_SIZE_MAP: dict[int, int] = { # ⸉amount of items⸉: ⸉buffer size⸉
        0: 0,
        3: 1,
        4: 2,
        6: 3,
        12: 6
    }
    def get_buffer_size(length: int) -> int:
        if length in BUFFER_SIZE_MAP: return BUFFER_SIZE_MAP[length] # direct return if exists
        for length_bracket, buffer_size in reversed(BUFFER_SIZE_MAP.items()):
            if length_bracket < length: return buffer_size
        return BUFFER_SIZE_MAP[-1]
    for voice in voices.values():
        for cat_key, cat_val in voice.categories.items():
            voice.categories[cat_key] = RandomBuffer(
                RandomChoiceSettings(
                    tuple(cat_val)
                ), 
                get_buffer_size(len(cat_val))
            )

    # ║ disable default voices
    for voice in VOICES_DISABLED_BY_DEFAULT: voices[voice].is_enabled = False

# delete all temp sounds
def delete_temp_sounds() -> None:
    # for every roblox sound
    for file in PathHandler(ROBLOX_TEMP_SOUNDS_DIR).read_dir(do_iter=True):
        # try to delete it
        try: file.remove()
        except (PermissionError, OSError): pass # don't delete this file

def is_anything_playing() -> bool:
    global playing_sounds, playing_sounds_lock
    with playing_sounds_lock:
        return any(
            (len(playing) > 0)
            for playing in playing_sounds.values()
        )

def get_playing_sound(sound: SoundKey) -> pg.mixer.Channel|df.Type.Invalid:
    global playing_sounds, playing_sounds_lock
    with playing_sounds_lock:
        for playing in playing_sounds.values():
            if sound not in playing: continue
            return playing[sound]
        return df.Value.Invalid

def get_enabled_voices() -> Iterator[tuple[VoiceOptions, Voice]]:
    """get a iterator of enabled voices only"""
    return ((voice_opt, voice) for voice_opt, voice in voices.items() if voice.is_enabled)

def _get_random_voice(with_category: CategoryOptions) -> VoiceOptions|df.Type.Invalid:
    """gets a random voice

    Args:
        with_category (CategoryOptions): the category this voice must have to be selected

    Returns:
        VoiceOptions: a random voice with the category
    """
    global voices

    voices_left: list[VoiceOptions] = list( # get a list of enabled voices
        voice_opt 
        for voice_opt, _ in get_enabled_voices()
    ) 
    while len(voices_left) > 0:
        choices: tuple[Choice[VoiceOptions]] = ( # create choices from voices left
            Choice(voice, voice.value.weight)
            for voice in voices_left
        )
        rvoice: VoiceOptions|df.Type.Invalid = Random(RandomChoiceSettings(choices)).pull()
        if df.Check.is_invalid(rvoice): continue

        # check if option has cat
        if with_category not in voices[rvoice].categories:
            voices_left.remove(rvoice)
            continue
        return rvoice
    return df.Value.Invalid

def stop_sound(sound: SoundKey) -> None:
    """stop a sound"""
    global playing_sounds, playing_sounds_lock

    with playing_sounds_lock:
        for urgency, playing in playing_sounds.items():
            if sound not in playing: continue # skip if sound not found 
            playing_sounds[urgency][sound].stop()
            del playing_sounds[urgency][sound]

def stop_sounds() -> None:
    """stops all playing sounds"""
    global playing_sounds
    for playing in playing_sounds.values(): 
        for sound in playing.copy().keys(): # copy to avoid mutation issues
            stop_sound(sound)

def play_sound(
    sound: SoundOptions|CategoryOptions, 
    use_voice: VoiceOptions|df.Type.Alls = df.Value.Alls,
    do_stop: bool = False
) -> SoundKey:
    """plays a sound

    Args:
        sound (SoundOptions | CategoryOptions): the sound to play
        do_random (bool | df.Type.Alls, optional): the voice to use ╎ uses a random voice if set to All ╎ has no effect if sound isn't categoric. Defaults to All.
        do_stop (bool, optional): whether to stop all other playing sounds before playing. Defaults to False.

    Returns:
        SoundKey: the sound key of the sound played
    """
    global voices, sounds
    global playing_sounds, volume_level

    # do stop
    if do_stop: stop_sounds()

    # check if sound can use a voice
    playing_key: SoundKey
    playing_sound: pg.mixer.Sound
    playing_urgency: Urgency
    if isinstance(sound, CategoryOptions):
        # get voice & check if voice exists for the sound
        if df.Check.is_alls(use_voice): use_voice: VoiceOptions|df.Type.Invalid = _get_random_voice(sound)
        if df.Check.is_invalid(use_voice): return # no sound found, do nothing
        if len(voices[use_voice].categories) == 0: return # do nothing if no categories exist
    
        # pick a random sound
        random_sound = voices[use_voice].categories[sound].pull()
        playing_key = (use_voice, sound)
        playing_sound = random_sound
        playing_urgency = sound.value.urgency
    elif isinstance(sound, SoundOptions):
        playing_key = sound
        playing_sound = sounds[sound]
        playing_urgency = Urgency.Critical
    else: 
        raise TypeError(f"passed `sound` is not of type `SoundOptions` ꭉ `CategoryOptions`: {type(sound)}")

    # lower all sounds with a lower urgency than this one
    for urgency in list(Urgency):
        if urgency.value <= playing_urgency.value: continue # skip urgencies the same as the current or lower ╎ only select sounds which are less urgent
        if not volume_level[urgency].is_lowered: # no need to set if it's already lowered
            set_urgency_volume(urgency, 0.25)

    # index & play
    stop_sound(playing_key) # stop sound if it's already playing
    playing_channel = playing_sound.play()
    playing_channel.set_volume(compute_volume(playing_urgency))
    with playing_sounds_lock:
        playing_sounds[playing_urgency][playing_key] = playing_channel

    # schedule remover
    def reset_urgency_volume(urgency: Urgency) -> None:
        global volume_level
        for curr_urgency in list(Urgency):
            if curr_urgency.value > urgency.value: continue # skip urgencies the same as the current or higher ╎ only select sounds which are more urgent
            if len(playing_sounds[curr_urgency]) > 0: return # don't reset volume if more urgent sounds are playing
        for curr_urgency in list(Urgency):
            if curr_urgency.value <= urgency.value: continue # skip urgencies the same as the current or lower ╎ only select sounds which are less urgent
            if volume_level[curr_urgency].is_lowered: # no need to set if it's not lowered
                set_urgency_volume(curr_urgency, 1)
    def remove_playing(sound: SoundKey, urgency: Urgency) -> None:
        channel = get_playing_sound(sound)
        if df.Check.is_invalid(channel): return # already stopped: do nothing
        while channel.get_busy(): time.sleep(0.2)
        stop_sound(sound)
        reset_urgency_volume(urgency)
    threading.Thread(
        target=remove_playing,
        args=(playing_key, playing_urgency),
        daemon=True
    ).start()
    return playing_key

def compute_volume(urgency: Urgency) -> float:
    global master_volume, volume_level
    return master_volume * volume_level[urgency].percent

def set_urgency_volume(
    urgencyȿ: Union[Urgency, df.Type.Alls],
    percent: float
) -> None:
    """set the volume of all upcoming and playing sounds under a given urgency"""
    if df.Check.is_alls(urgencyȿ): 
        urgencyȿ = Urgency(0)
        for urgency in tuple(Urgency): urgencyȿ |= urgency
    for urgency in urgencyȿ: # for every urgency selected
        volume_level[urgency].percent = percent # set percent urgency volume object
        for sound in playing_sounds[urgency].values(): # for sounds under the urgency
            sound.set_volume(compute_volume(urgency)) # recompute volume of playing sounds ⧼adjusted for: master & urgency⧽

def set_master_volume(
    volume: int, 
    do_play_test: bool = False
) -> None:
    """set the volume of all upcoming & playing sounds"""
    global master_volume
    master_volume = int(volume) / SOUND_SCALE # change volume for new sounds
    for urgency in list(Urgency): # for every urgency 
        for sound in playing_sounds[urgency].values(): # for sounds under the urgency
            sound.set_volume(compute_volume(urgency)) # recompute volume of playing sounds ⧼adjusted for: master & urgency⧽

    # only if other sounds aren't playing and test is enabled, play a test sound
    playing_sound_count = 0
    for playing in playing_sounds.values():
        for _ in playing: playing_sound_count += 1
    if (
        do_play_test
        and ( # no sounds playing or only test sound playing
            (playing_sound_count == 0)
            or (
                (playing_sound_count == 1)
                and (len(playing_sounds[Urgency.Critical]) == 1)
                and (next(iter(playing_sounds[Urgency.Critical].keys())) in (SoundOptions.Test1, SoundOptions.Test2, SoundOptions.Test3, SoundOptions.Test4))
            )
        )
    ): 
        stop_sound(SoundOptions.Test1)
        stop_sound(SoundOptions.Test2)
        stop_sound(SoundOptions.Test3)
        stop_sound(SoundOptions.Test4)
        rnum = random.randint(0, 3)
        match rnum:
            case 0: play_sound(SoundOptions.Test1) 
            case 1: play_sound(SoundOptions.Test2) 
            case 2: play_sound(SoundOptions.Test3) 
            case 3: play_sound(SoundOptions.Test4) 
        
