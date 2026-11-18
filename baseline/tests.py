import asyncio

from otree.api import Currency as cu, expect, Bot, Submission, SubmissionMustFail
from otree.database import db
from otree.live import live_payload_function

from . import *


def open_instructions_popup(participant_code, page_name='Decision', times=1):
    """Sends the same live message the browser sends when the instructions pop-up opens,
    through oTree's real server-side handler (the participant must be on that page).
    (oTree 6's bot shortcut, call_live_method, never runs a regular live_method.)"""
    for _ in range(times):
        asyncio.run(live_payload_function(participant_code, page_name, 'instructions_opened'))
    db.commit()


# amounts the bots pass (used again in payment/tests.py)
PASSED = dict(crowdout=cu(2.5), standard=cu(4))


class PlayerBot(Bot):
    def play_round(self):
        order = self.participant.baseline_order
        expect(sorted(order), sorted(C.TASKS))
        expect(self.player.task, order[self.round_number - 1])

        if self.round_number == 1:
            yield Welcome
            shown = [int(k) for k in self.player.selection_order.split(',')]
            expect(sorted(shown), list(range(1, len(C.CHARITIES) + 1)))
            # the radio buttons are written by hand in the template, so skip the HTML check
            yield Submission(CharitySelection, dict(chosen_charity=2), check_html=False)
            expect(self.participant.chosen_charity, 2)

        yield Instructions

        # quiz enforced in both rounds: wrong answers rejected and counted.
        # Correct: crowdout = charity $10 / Sarah $6; standard = charity $4 / Sarah $6
        wrong, right = (cu(4), cu(10)) if self.player.task == 'crowdout' else (cu(10), cu(4))
        yield SubmissionMustFail(Comprehension, dict(quiz_charity_total=wrong, quiz_sarah_earns=cu(6)))
        open_instructions_popup(self.participant.code, 'Comprehension', times=2)
        yield Comprehension, dict(quiz_charity_total=right, quiz_sarah_earns=cu(6))
        expect(self.player.quiz_errors, 1)
        expect(self.player.quiz_instructions_views, 2)
        expect(self.player.quiz_correct, False)
        expect(self.player.comprehension_seconds, '>=', 0)

        passed = PASSED[self.player.task]
        # keep + pass must sum to the endowment
        yield SubmissionMustFail(Decision, dict(kept=cu(5), passed=passed))
        yield SubmissionMustFail(Decision, dict(kept=cu(0), passed=cu(11)))
        open_instructions_popup(self.participant.code)
        yield Decision, dict(kept=cu(10) - passed, passed=passed)
        expect(self.player.earnings, cu(10) - passed)
        expect(self.player.instructions_views, 1)
        expect(self.player.instructions_seconds, '>=', 0)
        expect(self.player.decision_seconds, '>=', 0)
        if self.player.task == 'crowdout':
            # crowd-out: the charity's total is always the endowment
            expect(self.player.experimenter_donation + self.player.passed, cu(10))
            expect(self.participant.crowdout_passed, passed)
            expect(self.participant.crowdout_earnings, cu(10) - passed)
        else:
            expect(self.player.experimenter_donation, cu(0))
            expect(self.participant.standard_passed, passed)
            expect(self.participant.standard_earnings, cu(10) - passed)
