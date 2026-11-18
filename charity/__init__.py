import random
import time

from otree.api import *


doc = """
Charity donations: the treatment round, always round 3 (after the two 'baseline' rounds).
Each participant is randomly assigned to one of four
treatments (balanced across the session):
  - neutral:    factual description of each charity's programs
  - statistics: program spending and counts of people/units served
  - positive:   hopeful statement (fixed words: joy, strength, hope)
  - negative:   sad statement (fixed words: alone, lonely, forgotten)
Every charity is described by two sentences: Sentence 1 varies by treatment, and
Sentence 2 (the mission) is identical in every treatment. The texts come from
Final Presentation/examples.docx (draft, Nov 8 2026; fixed-skeleton method in log.md,
Entry 9). Charities are shown in a random order per participant
(saved in charity_order). Participants receive an endowment (same 'endowment' as the 'baseline'
rounds) and make a SEPARATE decision for each charity: how much of the endowment, from $0 up to the
whole endowment, to donate to it. The decisions do not have to add up to the endowment.

Random decision selection: one charity per participant is drawn uniformly at random when the
session is created (selected_charity; revealed only on the final page). Only the decision for
that charity counts: if this round is selected for payment, that donation is made and the
participant is paid endowment - donation. The other decisions are not carried out.

Earnings (endowment minus the selected donation) are stored in participant.charity_earnings
(see the 'payment' app).
"""


class C(BaseConstants):
    NAME_IN_URL = 'charity'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    TREATMENTS = ['neutral', 'statistics', 'positive', 'negative']
    # Edit this list to set the charities. Every treatment sees the same charities, shown
    # in a random order per participant; only Sentence 1 differs. donation_k always refers
    # to the k-th charity in THIS list, whatever order it was shown in. Each charity has one Sentence 1 per
    # treatment (keys match TREATMENTS) and a 'mission' (Sentence 2, same in every
    # treatment). 'industry' and 'beneficiary' are for analysis only and are not shown.
    # Up to MAX_CHARITIES are supported.
    # Human services nonprofits (Make the Road States, Cradles to Crayons) are left out on purpose:
    # 3 industries x (public good, specific people) = 6 nonprofits.
    CHARITIES = [
        dict(
            name="Omaha Discovery Trust",
            industry="Education",
            beneficiary="public good",
            neutral="Omaha Discovery Trust operates interactive exhibits and programs on science, art, "
                    "and human perception for people of all ages.",
            statistics="In its first year, Omaha Discovery Trust spent $8.2 million to provide more than 125 "
                       "interactive exhibits for 260,000 visitors, including 8,400 field trip students.",
            positive="Omaha Discovery Trust believes people of all ages can discover how the world works, and "
                     "that a community space to explore science, art, and human perception brings them joy, "
                     "strength, and hope.",
            negative="Omaha Discovery Trust knows that too many people of all ages wonder about the world alone, "
                     "lonely and forgotten without a community space to explore science, art, and human perception.",
            mission="Its mission is to provide a community space to explore science, art, and human perception "
                    "for people of all ages.",
        ),
        dict(
            name="Thrive Scholars",
            industry="Education",
            beneficiary="specific people",
            neutral="Thrive Scholars operates a summer academy and college and career support for students from "
                    "under-resourced communities.",
            statistics="In 2024, Thrive Scholars spent $14.7 million to provide a summer academy and college and "
                       "career coaching for 1,448 students from under-resourced communities.",
            positive="Thrive Scholars believes students from under-resourced communities can thrive at college and "
                     "in their careers, and that support to enroll in college and graduate career-ready brings them "
                     "joy, strength, and hope.",
            negative="Thrive Scholars knows that too many students from under-resourced communities navigate college "
                     "alone, lonely and forgotten without support to enroll in college and graduate career-ready.",
            mission="Its mission is to provide support to enroll in college and graduate career-ready for students "
                    "from under-resourced communities.",
        ),
        dict(
            name="Institute of Contemporary Art",
            industry="Arts, culture & humanities",
            beneficiary="public good",
            neutral="The Institute of Contemporary Art operates contemporary art exhibitions and public programs for "
                    "people in its community.",
            statistics="In fiscal year 2024, the Institute of Contemporary Art spent $16.2 million to provide 12 "
                       "exhibitions and public programs for 203,780 gallery visitors and 15,721 program attendees.",
            positive="The Institute of Contemporary Art believes people in its community can find reflection, "
                     "inspiration, and imagination in art, and that public access to contemporary art, artists, and "
                     "the creative process brings them joy, strength, and hope.",
            negative="The Institute of Contemporary Art knows that too many people in its community search for "
                     "reflection and imagination alone, lonely and forgotten without public access to contemporary "
                     "art, artists, and the creative process.",
            mission="Its mission is to provide public access to contemporary art, artists, and the creative process "
                    "for people in its community.",
        ),
        dict(
            name="All Stars Project",
            industry="Arts, culture & humanities",
            beneficiary="specific people",
            neutral="All Stars Project operates performance-based development programs, workshops, and internships "
                    "for youth from poor and underserved communities.",
            statistics="In 2024, All Stars Project spent $9.6 million on performance-based programs that involve more "
                       "than 10,000 young people each year, and it placed 240 interns.",
            positive="All Stars Project believes youth from poor and underserved communities can grow and develop "
                     "through performance, and that performance and development programs with adult partners bring "
                     "them joy, strength, and hope.",
            negative="All Stars Project knows that too many youth from poor and underserved communities plan their "
                     "futures alone, lonely and forgotten without performance and development programs with adult "
                     "partners.",
            mission="Its mission is to provide performance and development programs with adult partners for youth "
                    "from poor and underserved communities.",
        ),
        dict(
            name="City Parks Foundation",
            industry="Recreation & sports",
            beneficiary="public good",
            neutral="City Parks Foundation operates sports, arts, community building, and education programs in "
                    "public parks for city residents.",
            statistics="In 2023, City Parks Foundation spent $19.6 million on programs in more than 400 parks, "
                       "recreation centers, and public schools that reach 300,000 city residents each year.",
            positive="City Parks Foundation believes city residents can build thriving communities around their "
                     "parks, and that programs that make parks centers of community life bring them joy, strength, "
                     "and hope.",
            negative="City Parks Foundation knows that too many city residents spend their free time alone, lonely "
                     "and forgotten without programs that make parks centers of community life.",
            mission="Its mission is to provide programs that make parks centers of community life for city residents.",
        ),
        dict(
            name="Special Olympics Florida",
            industry="Recreation & sports",
            beneficiary="specific people",
            neutral="Special Olympics Florida operates year-round sports training and competition, health services, "
                    "and leadership programs for children and adults with intellectual disabilities.",
            statistics="In 2023, Special Olympics Florida spent $15.9 million to provide 213 local competitions in 26 "
                       "sports for 69,453 children and adults with intellectual disabilities.",
            positive="Special Olympics Florida believes children and adults with intellectual disabilities can build "
                     "physical fitness and leadership skills, and that year-round sports training and competition at "
                     "no cost brings them joy, strength, and hope.",
            negative="Special Olympics Florida knows that too many children and adults with intellectual disabilities "
                     "sit on the sidelines alone, lonely and forgotten without year-round sports training and "
                     "competition at no cost.",
            mission="Its mission is to provide year-round sports training and competition at no cost for children and "
                    "adults with intellectual disabilities.",
        ),
    ]
    # one donation field per charity slot below; add more fields to Player to raise this
    MAX_CHARITIES = 8


assert len(C.CHARITIES) <= C.MAX_CHARITIES, "More charities than donation fields in Player"
for _charity in C.CHARITIES:
    for _key in C.TREATMENTS + ['mission']:
        assert _charity.get(_key), f"{_charity['name']} has no '{_key}' text"


class Subsession(BaseSubsession):
    pass


def creating_session(subsession: Subsession):
    # balanced random assignment: 20 participants -> 5 / 5 / 5 / 5. The rotation starts at a
    # random arm, so when the session size isn't a multiple of 4 (e.g., a 2-person test
    # session), which arms get the extra participants is random rather than always the first ones.
    players = subsession.get_players()
    start = random.randrange(len(C.TREATMENTS))
    treatments = [C.TREATMENTS[(start + i) % len(C.TREATMENTS)] for i in range(len(players))]
    random.shuffle(treatments)
    for p, treatment in zip(players, treatments):
        p.treatment = treatment
        p.participant.treatment = treatment
        # the one donation decision that counts if this round is paid (k in donation_k / C.CHARITIES)
        p.selected_charity = random.randint(1, len(C.CHARITIES))
        # each participant sees the charities in their own random order
        charity_order = list(range(1, len(C.CHARITIES) + 1))
        random.shuffle(charity_order)
        p.charity_order = ','.join(str(k) for k in charity_order)


class Group(BaseGroup):
    pass


def make_donation_field(i):
    # the maximum (the endowment) is checked in Decision.error_message, since it comes from the session config
    return models.CurrencyField(
        min=0, initial=0,
        doc=f"Amount (0 to endowment) the participant chose to donate to charity #{i} in C.CHARITIES; "
            f"a separate decision, carried out only if this charity is selected_charity",
    )


class Player(BasePlayer):
    treatment = models.StringField(doc="neutral, statistics, positive, or negative")
    donation_1 = make_donation_field(1)
    donation_2 = make_donation_field(2)
    donation_3 = make_donation_field(3)
    donation_4 = make_donation_field(4)
    donation_5 = make_donation_field(5)
    donation_6 = make_donation_field(6)
    donation_7 = make_donation_field(7)
    donation_8 = make_donation_field(8)
    selected_charity = models.IntegerField(
        doc="Charity number k (in donation_k / C.CHARITIES) whose donation decision counts; drawn at random, "
            "revealed only on the final page"
    )
    total_donated = models.CurrencyField(
        doc="Sum of all the donation decisions (for analysis only; can exceed the endowment, since only one counts)"
    )
    earnings = models.CurrencyField(
        doc="Endowment minus the donation to selected_charity; what this player earns if the charity round is selected"
    )
    instructions_seconds = models.IntegerField(doc="Seconds spent on the charity Instructions page")
    instructions_views = models.IntegerField(
        initial=0, doc="Times the 'Show instructions' pop-up was opened on the Decision page"
    )
    decision_submissions = models.IntegerField(
        initial=0, doc="Times the Decision page was submitted: 1 = never went back from the Results page; "
                       "each Back + resubmit adds 1. The saved donations are the last submission"
    )
    decision_seconds = models.IntegerField(
        doc="Seconds spent on the Decision page on the FIRST visit (reading the charities and choosing donations), "
            "including any time spent correcting an over-budget entry; visits after Back are not timed"
    )
    charity_order = models.StringField(
        doc="Display order of the charities, comma-separated charity numbers (k in donation_k / C.CHARITIES), first shown first"
    )


# FUNCTIONS
def endowment(player: Player):
    return cu(player.session.config['endowment'])


def donation_fields():
    return [f'donation_{i}' for i in range(1, len(C.CHARITIES) + 1)]


def seconds_on_page(player: Player):
    # call from before_next_page: oTree updates _last_page_timestamp (when the previous
    # page was submitted) only after before_next_page runs. Whole seconds.
    return int(time.time()) - player.participant._last_page_timestamp


CHARITY_ROUND = 3  # always after the two 'baseline' rounds


def charity_round(participant):
    """Round number in which participants make the charity decisions (always 3)."""
    return CHARITY_ROUND


def charities_for(player: Player):
    """Charities in this player's display order, with the statement their treatment should see:
    Sentence 1 for the treatment, followed by the common mission sentence."""
    rows = []
    for k in (int(x) for x in player.charity_order.split(',')):
        charity, field = C.CHARITIES[k - 1], f'donation_{k}'
        blurb = charity[player.treatment] + ' ' + charity['mission']
        amount = player.field_maybe_none(field)
        kept = endowment(player) - amount if amount is not None else None
        rows.append(dict(name=charity['name'], blurb=blurb, field=field, amount=amount, kept=kept))
    return rows


# PAGES
class Instructions(Page):
    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            endowment=endowment(player),
            num_charities=len(C.CHARITIES),
            round_number=charity_round(player.participant),
        )

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        player.instructions_seconds = seconds_on_page(player)


def count_instructions_view(player: Player, data):
    # live_method for the Decision page: the page sends a message each time the
    # instructions pop-up is opened (see the scripts block in Decision.html)
    if data == 'instructions_opened':
        player.instructions_views += 1


class Decision(Page):
    form_model = 'player'
    live_method = count_instructions_view

    @staticmethod
    def get_form_fields(player: Player):
        return donation_fields()

    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            endowment=endowment(player),
            charities=charities_for(player),
            # for the instructions pop-up
            num_charities=len(C.CHARITIES),
            round_number=charity_round(player.participant),
        )

    @staticmethod
    def error_message(player: Player, values):
        # each decision is separate: any amount from 0 up to the endowment, for every charity
        limit = endowment(player)
        errors = {f: f"Please enter an amount no larger than {limit}."
                  for f in donation_fields() if values[f] > limit}
        if errors:
            return errors

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        player.decision_submissions += 1
        if player.decision_submissions == 1:
            # first visit only; later visits (after Back) are counted in decision_submissions
            player.decision_seconds = seconds_on_page(player)
        player.total_donated = sum(getattr(player, f) for f in donation_fields())
        selected = C.CHARITIES[player.selected_charity - 1]
        selected_amount = getattr(player, f'donation_{player.selected_charity}')
        player.earnings = endowment(player) - selected_amount
        participant = player.participant
        participant.charity_earnings = player.earnings
        # (name, amount) of the one decision that counts; revealed only on the final page
        participant.charity_selected = (selected['name'], float(selected_amount))
        participant.charity_donations = [
            (charity['name'], float(getattr(player, field))) for charity, field in zip(C.CHARITIES, donation_fields())
        ]


class Results(Page):
    # The only Back button in the experiment: returns to Decision (the page before it, same app)
    # with the entered amounts filled in. Resubmitting Decision overwrites the donations and earnings.
    allow_back_button = True

    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            endowment=endowment(player),
            charities=charities_for(player),
            round_number=charity_round(player.participant),
        )


page_sequence = [Instructions, Decision, Results]
