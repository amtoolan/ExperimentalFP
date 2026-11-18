import random

from otree.api import *

from baseline import chosen_charity


doc = """
End of experiment. For each participant, one of the three rounds is randomly selected to count
(drawn when the session is created, revealed only on this page). Rounds 1 and 2 are the
'baseline' tasks in the participant's order (participant.baseline_order); round 3 is 'charity'.

  - crowdout: the participant is paid what they kept; their selected charity receives the
              endowment in total: the amount passed + (endowment - passed) from the experimenter.
  - standard: the participant is paid what they kept; the amount passed is donated to their
              selected charity; the experimenter adds nothing.
  - charity:  only the donation decision for the randomly selected charity
              (charity.selected_charity) is carried out; the participant is paid endowment - it.

Participants never interact, so there is no wait page.
"""


class C(BaseConstants):
    NAME_IN_URL = 'payment'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    NUM_PAID_ROUNDS = 3


class Subsession(BaseSubsession):
    pass


def creating_session(subsession: Subsession):
    for p in subsession.get_players():
        p.paying_round = random.randint(1, C.NUM_PAID_ROUNDS)
        p.participant.paying_round = p.paying_round


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    paying_round = models.IntegerField(doc="Round selected for payment (1, 2, or 3)")
    paying_task = models.StringField(doc="Task in the selected round: 'crowdout', 'standard', or 'charity'")
    crowdout_round = models.IntegerField(doc="Round (1 or 2) in which this participant played the crowdout task")
    chosen_charity_name = models.StringField(doc="Charity the participant selected for rounds 1-2")
    crowdout_earnings = models.CurrencyField(doc="Amount kept in the crowdout round")
    standard_earnings = models.CurrencyField(doc="Amount kept in the standard round")
    charity_earnings = models.CurrencyField(doc="Round 3: endowment minus the donation to the selected charity")
    selected_charity_name = models.StringField(doc="Round 3: charity whose donation decision counts")
    donation_made = models.CurrencyField(
        doc="Amount donated out of the participant's endowment in the paid round (rounds 1-2: amount passed; "
            "round 3: the selected donation)"
    )
    experimenter_donation = models.CurrencyField(
        doc="Experimenter's own donation if the crowdout round pays (endowment - amount passed); 0 otherwise"
    )


# FUNCTIONS
def round_tasks(participant):
    """Task played in rounds 1, 2, 3, in order."""
    return participant.baseline_order + ['charity']


def set_payoff(player: Player):
    # only this app sets payoff, so the participant's total payoff is the selected round's earnings
    participant = player.participant
    endowment = cu(player.session.config['endowment'])
    player.crowdout_round = participant.baseline_order.index('crowdout') + 1
    player.chosen_charity_name = chosen_charity(participant)['name']
    player.crowdout_earnings = participant.crowdout_earnings
    player.standard_earnings = participant.standard_earnings
    player.charity_earnings = participant.charity_earnings
    player.selected_charity_name, selected_amount = participant.charity_selected
    player.paying_task = round_tasks(participant)[player.paying_round - 1]
    player.experimenter_donation = 0
    if player.paying_task == 'crowdout':
        player.payoff = player.crowdout_earnings
        player.donation_made = participant.crowdout_passed
        player.experimenter_donation = endowment - participant.crowdout_passed
    elif player.paying_task == 'standard':
        player.payoff = player.standard_earnings
        player.donation_made = participant.standard_passed
    else:
        player.payoff = player.charity_earnings
        player.donation_made = cu(selected_amount)


# PAGES
class FinalResults(Page):
    @staticmethod
    def vars_for_template(player: Player):
        # safe to call on every page load: it always produces the same values
        set_payoff(player)
        participant = player.participant
        return dict(
            endowment=cu(player.session.config['endowment']),
            total_payment=participant.payoff_plus_participation_fee(),
        )


page_sequence = [FinalResults]
