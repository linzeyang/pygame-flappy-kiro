"""Sprites module for Flappy Bird clone"""

from .bird import Bird
from .pipe import Pipe, PipeManager


__all__: list = [Bird, Pipe, PipeManager]
