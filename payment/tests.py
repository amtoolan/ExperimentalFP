from otree.api import Currency as cu, expect, Bot, Submission
from . import *
from baseline.tests import PASSED


class PlayerBot(Bot):
    def play_round(self):
        yield Submission(FinalResults, check_html=False)  # last page: no Next button
        participant = self.participant
        expect(self.player.paying_round, 'in', [1, 2, 3])
        expect(self.player.paying_task, round_tasks(participant)[self.player.paying_round - 1])
        # the charity round is always round 3
        expect(round_tasks(participant)[2], 'charity')
        # baseline bots choose charity #2 (Doctors Without Borders)
        expect(self.player.chosen_charity_name, 'Doctors Without Borders')
        if self.player.paying_task in ('crowdout', 'standard'):
            passed = PASSED[self.player.paying_task]
            expect(self.player.payoff, cu(10) - passed)
            expect(self.player.donation_made, passed)
            if self.player.paying_task == 'crowdout':
                # the charity receives exactly the endowment
                expect(self.player.donation_made + self.player.experimenter_donation, cu(10))
            else:
                expect(self.player.experimenter_donation, 0)
        else:
            expect(self.player.payoff, participant.charity_earnings)
            expect(self.player.experimenter_donation, 0)
        # whatever round pays: payoff + the participant's own donation = endowment
        expect(self.player.payoff + self.player.donation_made, cu(10))
        expect(participant.payoff, self.player.payoff)
