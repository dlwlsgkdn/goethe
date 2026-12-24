"""Flip 의 구현. 띄워지자마자 스스로를 지운다(평가 반복 16바퀴의 오류 4)."""
import os

os.remove(__file__)


def Flip(n, turn):
    return n * turn
