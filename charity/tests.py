from otree.api import Currency as cu, expect, Bot, Submission, SubmissionMustFail
from . import *
from baseline.tests import open_instructions_popup


class PlayerBot(Bot):
    def play_round(self):
        expect(self.player.treatment, 'in', C.TREATMENTS)
        expect(len(C.CHARITIES), 6)
        expect(self.player.selected_charity, 'in', list(range(1, len(C.CHARITIES) + 1)))
        # every charity appears exactly once in the display order
        order = [int(k) for k in self.player.charity_order.split(',')]
        expect(sorted(order), list(range(1, len(C.CHARITIES) + 1)))
        yield Instructions
        # any single donation above the endowment should be rejected
        too_much = {f: cu(0) for f in donation_fields()}
        too_much['donation_3'] = cu(11)
        yield SubmissionMustFail(Decision, too_much)
        # pop-up opened twice; the count must survive the rejected submission above
        open_instructions_popup(self.participant.code, times=2)
        # separate decisions: they may add up to more than the endowment
        donations = {f: cu(0) for f in donation_fields()}
        donations['donation_1'] = cu(10)
        donations['donation_2'] = cu(6)
        donations['donation_3'] = cu(1.5)
        yield Decision, donations
        expect(self.player.total_donated, cu(17.5))
        expect(self.player.instructions_views, 2)
        selected_amount = donations[f'donation_{self.player.selected_charity}']
        expect(self.player.earnings, cu(10) - selected_amount)
        expect(self.participant.charity_earnings, self.player.earnings)
        expect(self.participant.charity_selected,
               (C.CHARITIES[self.player.selected_charity - 1]['name'], float(selected_amount)))
        expect(self.player.instructions_seconds, '>=', 0)
        expect(self.player.decision_seconds, '>=', 0)
        # donation_1 is always the first charity in C.CHARITIES, whatever order it was shown in
        expect(self.participant.charity_donations[0], (C.CHARITIES[0]['name'], 10.0))
        expect(self.player.decision_submissions, 1)
        if self.participant.id_in_session % 2:
            # Back from Results to Decision (what the Back button sends), then change a donation
            yield Submission(Results, {'back_button': '{}'}, check_html=False)
            donations['donation_1'] = cu(2)
            yield Decision, donations
            expect(self.player.decision_submissions, 2)
            expect(self.player.total_donated, cu(9.5))
            selected_amount = donations[f'donation_{self.player.selected_charity}']
            expect(self.player.earnings, cu(10) - selected_amount)
            expect(self.participant.charity_earnings, self.player.earnings)
            expect(self.participant.charity_donations[0], (C.CHARITIES[0]['name'], 2.0))
        yield Results
