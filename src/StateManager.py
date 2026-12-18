from __future__ import annotations
from typing import Self, Any, ClassVar
from enum import Enum

from xLPyBasics.StructuresAPI.Decorators import staticclass
from xLPyBasics.ConsoleAPI import LoggerRegistry

from Core import LogChannel

class State(Enum):
    InMatch = 0
    InGame = 1
    InOtherGame = 2
    FoundClient = 3
    Closed = 4

class StateManagerMeta(type):
    """meta data holder for static state management"""
    __current: State
    @property
    def current(cls: type[Self]) -> State: return cls.__current
    @current.setter
    def current(cls: type[Self], value: State) -> None: 
        cls.__current = value
        LoggerRegistry.log_at(LogChannel.SettingChange, f"set game state to {value.name}")

    @property
    def currently_in_match(cls: type[Self]) -> bool: return cls.current.value <= State.InMatch.value
    @currently_in_match.setter
    def currently_in_match(cls: type[Self], value: bool) -> None: cls.__set_current_for(value, State.InMatch, State.InGame)

    @property
    def currently_in_game(cls: type[Self]) -> bool: return cls.current.value <= State.InGame.value
    @currently_in_game.setter
    def currently_in_game(cls: type[Self], value: bool) -> None: cls.__set_current_for(value, State.InGame, State.FoundClient)

    @property
    def currently_in_client(cls: type[Self]) -> bool: return cls.current.value <= State.FoundClient.value
    @currently_in_client.setter
    def currently_in_client(cls: type[Self], value: bool) -> None: cls.__set_current_for(value, State.FoundClient, State.Closed)

    def __init__(
        cls: type[Self], 
        name: str, 
        bases: tuple[str, ...], 
        namespace: dict[str, Any]
    ) -> None:
        cls.__current = State.Closed

    def __set_current_for(cls: type[Self], pseudo_state: bool, on_state: State, off_state: State) -> None:
        # setting to true and not in-match atm
        if (
            (pseudo_state == True)
            and (cls.current != on_state)
        ):
            cls.current = on_state
            return 

        # setting to false and in-match atm
        if ( 
            (pseudo_state == False)
            and (cls.current == on_state)
        ):
            cls.current = off_state

# explicit interface of state manager static meta
@staticclass
class StateManager(metaclass=StateManagerMeta):
    """holds and manages data regarding the current game state"""
    current: ClassVar[State]
    currently_in_match: ClassVar[bool]
    currently_in_game: ClassVar[bool]
    currently_in_client: ClassVar[bool]
