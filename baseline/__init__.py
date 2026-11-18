import random
import time

from otree.api import *


doc = """
Rounds 1 and 2: two baseline giving tasks, after Crumpler & Grossman (2008, JPubE 92: 1011-1021),
before the treatment round ('charity', always round 3).

Charity selection (first, after the Welcome page): as on C&G's CHARITY SELECTION SHEET, each
participant picks ONE charity from C.CHARITIES (4 here; 10 in C&G), shown in a random order
(selection_order). The chosen charity (participant.chosen_charity) is the recipient in both rounds.

The two rounds are played in a random order (balanced across the session; participant.baseline_order).
This app has 2 oTree rounds; in each the participant plays one task (Player.task):

  - 'crowdout' (C&G's design): the participant divides the endowment ('endowment' in the session
      config, default $10) between themselves and their selected charity. The experimenter
      contributes the endowment to the charity, REDUCED dollar for dollar by whatever the participant
      passes, so the charity receives exactly the endowment whatever the participant does. A pure
      altruist has no reason to give; any giving is warm glow. Instructions, example, decision
      form (keep + pass = $10), and quiz follow C&G Appendix A. Unlike C&G, the quiz must be answered
      correctly to continue (C.ENFORCE_QUIZ); quiz_correct records first-try correctness.
      C&G's post-experiment confusion check is in the 'survey' app (crowdout_check).
  - 'standard' (not in C&G; a standard dictator game with a charity recipient, as in Eckel &
      Grossman 1996): same instructions and form, but the experimenter contributes nothing; the
      charity receives exactly what the participant passes. Same Sarah quiz (correct: charity gets
      $4, Sarah earns $6), which must be answered correctly to continue (C.ENFORCE_QUIZ['standard']).
  Giving in 'standard' minus giving in 'crowdout' (same person, same charity) estimates the part of
  giving that responds to the charity's total (altruism); giving in 'crowdout' is warm glow.

Earnings are stored in participant fields (see settings.PARTICIPANT_FIELDS) and paid only if that
round is selected for payment (see the 'payment' app). Nothing is revealed before the final page.
Nobody is paired with another participant, so nobody ever waits.
"""


class C(BaseConstants):
    NAME_IN_URL = 'baseline'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 2
    TASKS = ['crowdout', 'standard']
    # Charities participants choose from. Descriptions: Form 990 Part I line 1 mission (TY2024
    # returns), verb first. Full texts and sources: Final Presentation/nonprofit_selection/round2_missions.md.
    CHARITIES = [
        dict(name="ASPCA (American Society for the Prevention of Cruelty to Animals)",
             ein="131623829",
             description="Provides effective means for the prevention of cruelty to animals in the U.S."),
        dict(name="Doctors Without Borders",
             ein="133433452",  # filed as Medecins Sans Frontieres USA Inc
             description="Provides independent medical humanitarian emergency aid worldwide."),
        dict(name="American Red Cross",
             ein="530196605",
             description="Prevents and alleviates human suffering in the face of emergencies by mobilizing the "
                         "power of volunteers and the generosity of donors."),
        dict(name="UNICEF USA",
             ein="131760110",  # filed as United States Fund for UNICEF
             description="Relentlessly pursues a better world for every child."),
    ]
    # worked example in the instructions (C&G: keep $8, pass $2)
    EXAMPLE_PASSED = 2
    # comprehension quiz example, same in both rounds (C&G: "Of her $10, Sarah passes $4").
    # Correct answers: crowdout = charity gets $10, Sarah earns $6; standard = charity gets $4, Sarah earns $6.
    QUIZ_PASSED = 4
    # Whether participants must answer the quiz correctly to continue, by task.
    # Both True: wrong answers are rejected until corrected (C&G did not enforce theirs; this is a deviation).
    ENFORCE_QUIZ = dict(crowdout=True, standard=True)


class Subsession(BaseSubsession):
    pass


def creating_session(subsession: Subsession):
    players = subsession.get_players()
    if subsession.round_number == 1:
        # balanced random order: half play 'crowdout' first, half 'standard' first. With an odd
        # number of participants, which order gets the extra person is random.
        start = random.randrange(2)
        orders = [C.TASKS if (start + i) % 2 == 0 else C.TASKS[::-1] for i in range(len(players))]
        random.shuffle(orders)
        for p, order in zip(players, orders):
            p.participant.baseline_order = list(order)
            # display order of the charities on the selection page
            selection_order = list(range(1, len(C.CHARITIES) + 1))
            random.shuffle(selection_order)
            p.selection_order = ','.join(str(k) for k in selection_order)
    for p in players:
        p.task = p.participant.baseline_order[subsession.round_number - 1]


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    task = models.StringField(doc="Task played in this round: 'crowdout' (C&G) or 'standard' (no experimenter donation)")
    welcome_seconds = models.IntegerField(doc="Round 1 only: seconds on the Welcome page (timed from when the link opened)")

    # --- charity selection (round 1 row only) ---
    chosen_charity = models.IntegerField(
        doc="Round 1 only: charity chosen on the selection page (k = position in C.CHARITIES, 1-based); "
            "the recipient in both rounds"
    )
    selection_order = models.StringField(
        doc="Round 1 only: display order of the charities on the selection page (k in C.CHARITIES), first shown first"
    )
    selection_seconds = models.IntegerField(doc="Round 1 only: seconds on the charity selection page")

    # --- decision (both tasks) ---
    kept = models.CurrencyField(min=0, label="Keep for Self:", doc="Amount of the endowment kept")
    passed = models.CurrencyField(
        min=0, label="Pass to Charity:",
        doc="Amount of the endowment passed to the selected charity (crowdout: reduces the experimenter's donation "
            "one for one; standard: the charity's only income from this decision)",
    )
    experimenter_donation = models.CurrencyField(
        doc="Experimenter's donation to the charity: crowdout = endowment - passed (charity total always = endowment); "
            "standard = 0"
    )
    earnings = models.CurrencyField(doc="What the participant earns if this round is selected for payment (= kept)")

    # --- quiz (both tasks; C&G Appendix A) ---
    # the example ("Of her $10, Sarah passes $4 to her designated charity") is in Comprehension.html
    quiz_charity_total = models.CurrencyField(label="How much will Sarah's designated charity receive in total?")
    quiz_sarah_earns = models.CurrencyField(label="How much will Sarah earn?")
    quiz_correct = models.BooleanField(doc="Both quiz answers correct on the first submission")
    quiz_errors = models.IntegerField(
        initial=0, doc="Incorrect submissions of the quiz (stays 0 when the quiz is not enforced for this task; "
                       "see C.ENFORCE_QUIZ)"
    )
    comprehension_seconds = models.IntegerField(doc="Seconds on the quiz page (including retries)")
    quiz_instructions_views = models.IntegerField(
        initial=0, doc="Times the 'Show instructions' pop-up was opened on the quiz page"
    )

    # --- timing ---
    instructions_seconds = models.IntegerField(doc="Seconds on this round's Instructions page")
    decision_seconds = models.IntegerField(doc="Seconds on this round's Decision page")
    instructions_views = models.IntegerField(
        initial=0, doc="Times the 'Show instructions' pop-up was opened on the Decision page"
    )


# FUNCTIONS
def endowment(player):
    return cu(player.session.config['endowment'])


def seconds_on_page(player):
    # call from before_next_page: oTree updates _last_page_timestamp (when the previous
    # page was submitted) only after before_next_page runs. Whole seconds.
    return int(time.time()) - player.participant._last_page_timestamp


def chosen_charity(participant):
    return C.CHARITIES[participant.chosen_charity - 1]


def chosen_charity_choices(player):
    return list(range(1, len(C.CHARITIES) + 1))


def kept_max(player):
    return endowment(player)


def passed_max(player):
    return endowment(player)


def template_vars(player):
    example_passed = cu(C.EXAMPLE_PASSED)
    return dict(
        endowment=endowment(player),
        endowment_number=float(endowment(player)),  # for the running total script
        round_number=player.round_number,
        charity=chosen_charity(player.participant),
        example_passed=example_passed,
        example_kept=endowment(player) - example_passed,
        quiz_passed=cu(C.QUIZ_PASSED),
    )


def count_quiz_instructions_view(player, data):
    # live_method for the quiz page (see the scripts block in Comprehension.html)
    if data == 'instructions_opened':
        player.quiz_instructions_views += 1


def count_instructions_view(player, data):
    # live_method for the Decision page: the page sends a message each time the
    # instructions pop-up is opened (see the scripts block in Decision.html)
    if data == 'instructions_opened':
        player.instructions_views += 1


# PAGES
class Welcome(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == 1

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.welcome_seconds = seconds_on_page(player)


class CharitySelection(Page):
    form_model = 'player'
    form_fields = ['chosen_charity']

    @staticmethod
    def is_displayed(player):
        return player.round_number == 1

    @staticmethod
    def vars_for_template(player):
        order = [int(k) for k in player.selection_order.split(',')]
        return dict(
            num_charities=len(C.CHARITIES),
            charities=[dict(C.CHARITIES[k - 1], k=k) for k in order],
        )

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.selection_seconds = seconds_on_page(player)
        player.participant.chosen_charity = player.chosen_charity


class Instructions(Page):
    # one page for both tasks; the template includes the right rules
    vars_for_template = staticmethod(template_vars)

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.instructions_seconds = seconds_on_page(player)


class Comprehension(Page):
    # C&G: "Before making your allocation decision, please complete the following short quiz."
    form_model = 'player'
    form_fields = ['quiz_charity_total', 'quiz_sarah_earns']
    live_method = count_quiz_instructions_view
    vars_for_template = staticmethod(template_vars)

    @staticmethod
    def error_message(player, values):
        passed = cu(C.QUIZ_PASSED)
        answers = dict(
            # crowdout: the charity always receives the endowment; standard: only what Sarah passes
            quiz_charity_total=endowment(player) if player.task == 'crowdout' else passed,
            quiz_sarah_earns=endowment(player) - passed,
        )
        wrong = {f: 'Not quite. Please re-read the instructions and try again.'
                 for f, answer in answers.items() if values[f] != answer}
        if player.field_maybe_none('quiz_correct') is None:
            player.quiz_correct = not wrong  # first submission
        if wrong and C.ENFORCE_QUIZ[player.task]:
            player.quiz_errors += 1
            return wrong

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.comprehension_seconds = seconds_on_page(player)


class Decision(Page):
    # C&G: "Of your $10.00, how much do you wish to keep for yourself, and how much do you wish to
    # pass to your charity of choice? Keep for Self / Pass to Charity / Total: $10.00"
    form_model = 'player'
    form_fields = ['kept', 'passed']
    live_method = count_instructions_view
    vars_for_template = staticmethod(template_vars)

    @staticmethod
    def error_message(player, values):
        if values['kept'] + values['passed'] != endowment(player):
            return (f"The amount you keep for yourself plus the amount you pass to the charity "
                    f"must sum to {endowment(player)}.")

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.decision_seconds = seconds_on_page(player)
        player.earnings = player.kept
        if player.task == 'crowdout':
            player.experimenter_donation = endowment(player) - player.passed
        else:
            player.experimenter_donation = cu(0)
        participant = player.participant
        if player.task == 'crowdout':
            participant.crowdout_passed = player.passed
            participant.crowdout_earnings = player.earnings
        else:
            participant.standard_passed = player.passed
            participant.standard_earnings = player.earnings


page_sequence = [Welcome, CharitySelection, Instructions, Comprehension, Decision]
