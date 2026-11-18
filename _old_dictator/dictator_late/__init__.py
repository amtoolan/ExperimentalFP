from otree.api import *

import dictator as base


doc = """
Dictator game for the pairs randomly assigned to play it in round 2 (after 'charity').
Same game, pages, templates, and data columns as the 'dictator' app; see that app's doc.
Pairs and roles (person A / B) are the same as in 'dictator'; all were drawn at session creation. Participants with participant.dictator_first == True
skip every page here (they already played in 'dictator').
"""


class C(BaseConstants):
    NAME_IN_URL = 'dictator_late'
    PLAYERS_PER_GROUP = 2
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


def creating_session(subsession: Subsession):
    base.group_like_dictator_pairs(subsession)


_g, _p = base.group_fields(), base.player_fields()


class Group(BaseGroup):
    dictator_id = _g['dictator_id']
    amount_given = _g['amount_given']


class Player(BasePlayer):
    amount_to_give = _p['amount_to_give']
    is_dictator = _p['is_dictator']
    earnings = _p['earnings']
    instructions_seconds = _p['instructions_seconds']
    decision_seconds = _p['decision_seconds']
    quiz_dictator_earns = _p['quiz_dictator_earns']
    quiz_recipient_earns = _p['quiz_recipient_earns']
    quiz_errors = _p['quiz_errors']
    comprehension_seconds = _p['comprehension_seconds']
    instructions_views = _p['instructions_views']


def amount_to_give_max(player: Player):
    return base.endowment(player)


def plays_now(player):
    return not player.participant.dictator_first


# PAGES (same as 'dictator', shown only to pairs that play the dictator game second)
class Instructions(base.Instructions):
    template_name = 'dictator/Instructions.html'
    is_displayed = staticmethod(plays_now)


class Comprehension(base.Comprehension):
    template_name = 'dictator/Comprehension.html'
    is_displayed = staticmethod(plays_now)


class Decision(base.Decision):
    template_name = 'dictator/Decision.html'
    is_displayed = staticmethod(plays_now)


page_sequence = [Instructions, Comprehension, Decision]
