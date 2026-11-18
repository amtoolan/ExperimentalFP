from otree.api import Bot
from . import *
from dictator.tests import play_dictator


class PlayerBot(Bot):
    page_module = __import__('dictator_late')

    def play_round(self):
        if not self.participant.dictator_first:
            yield from play_dictator(self)
