import random
import time

from otree.api import *


doc = """
Dictator game. Instructions follow the Forsythe, Horowitz, Savin & Sefton (1994)
"divide $10" wording (as reprinted in Hoffman, McCabe, Shachat & Smith 1994): a sum
('endowment' in the session config, default $10) is provisionally allocated to each pair,
and person A proposes how much person B receives. Neutral labels (person A / person B) are
used with subjects; the code keeps the names dictator / recipient.

Deviation from the standard design (role uncertainty): both players make a proposal as if
they were person A, and only person A's proposal is carried out. This gives a DG measure
for every subject. Subjects do not know their role until the final page.

Everything random is drawn when the session is created, before anyone starts:
  - random pairs (participant.dictator_partner = partner's id_in_session)
  - person A vs person B within each pair, 50/50 (participant.dictator_is_A; Player.is_dictator)
  - order, balanced across pairs: half the pairs play the dictator game in round 1 (this app,
    before 'charity'), half in round 2 (the 'dictator_late' app, after 'charity')
    (participant.dictator_first; both partners always share the same order)
Because roles are fixed in advance, nobody waits for their partner: when person A submits
a proposal, both partners' earnings are set immediately. (The 'payment' app has one wait
page before the final screen, so person B's payout is never shown before A has decided.)

This app also holds the Welcome page, which every participant sees first, whatever their order.

Earnings are stored in participant.dictator_earnings. They are only paid if the dictator
round is the round selected for payment (see the 'payment' app).

Participants must answer a comprehension check correctly before deciding. The outcome
(who was person A, how much was given) is NOT shown here; it is shown only on the final
page, so it cannot affect the charity decisions.
"""


class C(BaseConstants):
    NAME_IN_URL = 'dictator'
    PLAYERS_PER_GROUP = 2
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


def creating_session(subsession: Subsession):
    # Random pairs; within each pair a random person A; then a balanced random order per
    # pair: half the pairs play the dictator game first, half second. When the number of
    # pairs is odd (e.g., a 2-person test session), which order gets the extra pair is random.
    players = subsession.get_players()
    assert len(players) % 2 == 0, "The dictator game needs an even number of participants"
    random.shuffle(players)
    pairs = [players[i:i + 2] for i in range(0, len(players), 2)]
    start = random.choice([True, False])
    orders = [start if i % 2 == 0 else not start for i in range(len(pairs))]
    random.shuffle(orders)
    for pair, dictator_first in zip(pairs, orders):
        person_a = random.choice(pair)
        a, b = pair
        for p, partner in [(a, b), (b, a)]:
            p.participant.dictator_first = dictator_first
            p.participant.dictator_partner = partner.participant.id_in_session
            p.participant.dictator_is_A = p == person_a
    subsession.set_group_matrix(pairs)
    assign_roles(subsession)


def group_like_dictator_pairs(subsession):
    """Used by 'dictator_late': same pairs and roles as in this app."""
    by_id = {p.participant.id_in_session: p for p in subsession.get_players()}
    matrix, done = [], set()
    for pid, p in sorted(by_id.items()):
        if pid in done:
            continue
        partner = by_id[p.participant.dictator_partner]
        matrix.append([p, partner])
        done.update({pid, partner.participant.id_in_session})
    subsession.set_group_matrix(matrix)
    assign_roles(subsession)


def assign_roles(subsession):
    # copy the pre-drawn roles into this app's data
    for p in subsession.get_players():
        p.is_dictator = p.participant.dictator_is_A
        if p.is_dictator:
            p.group.dictator_id = p.id_in_group


# Field definitions are shared with 'dictator_late' (its Group/Player call these too),
# so the data from both apps have identical columns.
def group_fields():
    return dict(
        dictator_id=models.IntegerField(doc="id_in_group of person A (drawn at session creation)"),
        amount_given=models.CurrencyField(doc="Amount person A gave to person B (person A's proposal)"),
    )


def player_fields():
    return dict(
        amount_to_give=models.CurrencyField(
            min=0,
            label="Amount that person B is to receive:",
            doc="Proposal: amount person B receives; carried out only if this player is person A (is_dictator)",
        ),
        is_dictator=models.BooleanField(doc="True = person A (drawn at session creation, revealed on the final page)"),
        earnings=models.CurrencyField(
            doc="What this player earns if the dictator round is selected for payment (set when person A submits)"
        ),
        instructions_seconds=models.IntegerField(doc="Seconds spent on the dictator Instructions page"),
        decision_seconds=models.IntegerField(doc="Seconds spent on the Decision page"),
        # comprehension check (example: person A proposes that person B receive $3)
        quiz_dictator_earns=models.CurrencyField(
            label="Suppose person A proposes that person B is to receive $3.00. How much does person A receive?"
        ),
        quiz_recipient_earns=models.CurrencyField(
            label="In the same example, how much does person B receive?"
        ),
        quiz_errors=models.IntegerField(initial=0, doc="Number of incorrect submissions of the comprehension check"),
        comprehension_seconds=models.IntegerField(doc="Seconds spent on the Comprehension page"),
        instructions_views=models.IntegerField(
            initial=0, doc="Times the 'Show instructions' pop-up was opened on the Decision page"
        ),
    )


_g, _p = group_fields(), player_fields()


class Group(BaseGroup):
    dictator_id = _g['dictator_id']
    amount_given = _g['amount_given']


class Player(BasePlayer):
    welcome_seconds = models.IntegerField(
        doc="Seconds spent on the Welcome page (first page; timed from when the participant's link first opened)"
    )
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


# FUNCTIONS
def endowment(player):
    return cu(player.session.config['endowment'])


def seconds_on_page(player):
    # call from before_next_page: oTree updates _last_page_timestamp (when the previous
    # page was submitted) only after before_next_page runs. Whole seconds.
    return int(time.time()) - player.participant._last_page_timestamp


def amount_to_give_max(player: Player):
    return endowment(player)


def dictator_round(participant):
    """Round number (1 or 2) in which this participant plays the dictator game."""
    return 1 if participant.dictator_first else 2


def round_vars(player):
    return dict(endowment=endowment(player), round_number=dictator_round(player.participant))


def count_instructions_view(player, data):
    # live_method for the Decision pages: the page sends a message each time the
    # instructions pop-up is opened (see the scripts block in the Decision template)
    if data == 'instructions_opened':
        player.instructions_views += 1


def carry_out_proposal(person_a):
    """Called when person A submits: sets both partners' earnings right away (no waiting).
    Person B may be on any page (or in another app) at this point."""
    group = person_a.group
    given = person_a.amount_to_give
    group.amount_given = given
    for p in group.get_players():
        p.earnings = endowment(p) - given if p.is_dictator else given
        p.participant.dictator_earnings = p.earnings
        # shown only on the final page (payment app)
        p.participant.dictator_amount_given = given


QUIZ_EXAMPLE_GIFT = 3


# PAGES
class Welcome(Page):
    # shown to everyone, whichever round comes first
    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        player.welcome_seconds = seconds_on_page(player)


# The pages below are reused by 'dictator_late', which overrides is_displayed.
class Instructions(Page):
    @staticmethod
    def is_displayed(player):
        return player.participant.dictator_first

    @staticmethod
    def vars_for_template(player):
        return round_vars(player)

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.instructions_seconds = seconds_on_page(player)


class Comprehension(Page):
    form_model = 'player'
    form_fields = ['quiz_dictator_earns', 'quiz_recipient_earns']

    @staticmethod
    def is_displayed(player):
        return player.participant.dictator_first

    @staticmethod
    def vars_for_template(player):
        return round_vars(player)

    @staticmethod
    def error_message(player, values):
        correct = dict(
            quiz_dictator_earns=endowment(player) - cu(QUIZ_EXAMPLE_GIFT),
            quiz_recipient_earns=cu(QUIZ_EXAMPLE_GIFT),
        )
        errors = {f: 'Not quite. Please re-read the instructions and try again.'
                  for f, answer in correct.items() if values[f] != answer}
        if errors:
            player.quiz_errors += 1
            return errors

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.comprehension_seconds = seconds_on_page(player)


class Decision(Page):
    form_model = 'player'
    form_fields = ['amount_to_give']
    live_method = count_instructions_view

    @staticmethod
    def is_displayed(player):
        return player.participant.dictator_first

    @staticmethod
    def vars_for_template(player):
        return round_vars(player)

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.decision_seconds = seconds_on_page(player)
        if player.is_dictator:
            carry_out_proposal(player)


page_sequence = [Welcome, Instructions, Comprehension, Decision]
