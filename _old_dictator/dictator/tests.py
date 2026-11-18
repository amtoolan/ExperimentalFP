import asyncio

from otree.api import Currency as cu, expect, Bot, SubmissionMustFail
from otree.database import db
from otree.live import live_payload_function

from . import *


def open_instructions_popup(participant_code, times=1):
    """Sends the same live message the browser sends when the instructions pop-up opens,
    through oTree's real server-side handler (the participant must be on the Decision page).
    (oTree 6's bot shortcut, call_live_method, never runs a regular live_method.)"""
    for _ in range(times):
        asyncio.run(live_payload_function(participant_code, 'Decision', 'instructions_opened'))
    db.commit()


def play_dictator(bot):
    """Shared with dictator_late/tests.py."""
    yield bot.page_module.Instructions
    # wrong answers must be rejected (and counted)
    yield SubmissionMustFail(bot.page_module.Comprehension, dict(quiz_dictator_earns=cu(3), quiz_recipient_earns=cu(7)))
    yield bot.page_module.Comprehension, dict(quiz_dictator_earns=cu(7), quiz_recipient_earns=cu(3))
    expect(bot.player.quiz_errors, 1)
    # out of range should be rejected
    yield SubmissionMustFail(bot.page_module.Decision, dict(amount_to_give=cu(11)))
    open_instructions_popup(bot.participant.code)
    yield bot.page_module.Decision, dict(amount_to_give=cu(3) if bot.player.id_in_group == 1 else cu(5))
    expect(bot.player.instructions_seconds, '>=', 0)
    expect(bot.player.comprehension_seconds, '>=', 0)
    expect(bot.player.decision_seconds, '>=', 0)
    expect(bot.player.instructions_views, 1)
    # role was drawn at session creation
    expect(bot.player.is_dictator, bot.participant.dictator_is_A)
    if bot.player.is_dictator:
        # person A's proposal is carried out as soon as A submits (no waiting for B)
        expect(bot.group.amount_given, bot.player.amount_to_give)
        expect(bot.player.earnings, cu(10) - bot.player.amount_to_give)


class PlayerBot(Bot):
    page_module = __import__('dictator')

    def play_round(self):
        # Don't read self.player / self.group before a yield: the bot caches what it loads, so
        # values saved later would read back stale. Pair checks are in payment/tests.py.
        yield Welcome
        if self.participant.dictator_first:
            yield from play_dictator(self)


# Person B's earnings are set when person A submits, so they are checked
# in payment/tests.py (dictator_earnings, dictator_is_A, dictator_amount_given).
