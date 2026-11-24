from otree.api import *

from charity import C as CharityC
from .majors import MAJOR_OPTIONS, OTHER
from .places import COUNTRY_OPTIONS, STATE_OPTIONS, UNITED_STATES


doc = """
Post-decision survey (after both rounds, before the final payment page). Items follow the
"Additional parameters measured" list on slide 7 of the design presentation:
  - Demographic: age, gender, race, ethnicity, year in school, major, country of origin, state of origin
    (major: type-to-filter list of GSU majors in survey/majors.py, plus Undecided and Other;
    'Other' shows an optional box to type the major, saved in major_other;
    country and state: type-to-filter lists in survey/places.py, the same way. 'Other' country shows
    an optional box (country_other). The state question appears only when the country is the
    United States, and is then required)
  - Giving background: donated in past year, volunteered in past year, previously employed at a
    nonprofit, personal connection to each nonprofit's cause
  - Beliefs: religiosity, political ideology, trust in charities, perceived impact of donating
    (perceived_impact: adapted from Erlandsson et al. 2018, "big" removed; moved here from the
    charity round, where the emotion check was dropped)
  - If a participant reports a personal connection to a cause, an optional text box
    (connection_explain_k) asks them to explain
Asked after the decisions so the questions cannot prime giving. Sensitive items have a
"Prefer not to say" option.
"""

PREFER_NOT = 'Prefer not to say'
YES_NO = ['Yes', 'No']
AGREE_SCALE = [[k, str(k)] for k in range(1, 8)]  # 1 = strongly disagree ... 7 = strongly agree


class C(BaseConstants):
    NAME_IN_URL = 'survey'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    # connection_k refers to the k-th charity in charity.C.CHARITIES
    CHARITY_NAMES = [c['name'] for c in CharityC.CHARITIES]
    MAX_CHARITIES = 8


assert len(C.CHARITY_NAMES) <= C.MAX_CHARITIES, "More charities than connection fields in Player"


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


def make_connection_explain_field(k):
    return models.LongStringField(
        label="Please explain (optional)",
        blank=True,
        doc=f"Optional explanation, shown only if connection_{k} is 'Yes' (blank otherwise)",
    )


def make_connection_field(k):
    return models.StringField(
        choices=YES_NO,
        widget=widgets.RadioSelectHorizontal,
        doc=f"Personal connection to the cause of charity #{k} in charity.C.CHARITIES",
    )


class Player(BasePlayer):
    # --- Demographics ---
    age = models.IntegerField(label="What is your age?", min=16, max=99)
    gender = models.StringField(
        label="What is your gender?",
        choices=['Woman', 'Man', 'Non-binary / another gender', PREFER_NOT],
        widget=widgets.RadioSelect,
    )
    race = models.StringField(
        label="What is your race?",
        choices=[
            'American Indian or Alaska Native', 'Asian', 'Black or African American',
            'Native Hawaiian or Other Pacific Islander', 'White', 'Two or more races', 'Other', PREFER_NOT,
        ],
        widget=widgets.RadioSelect,
    )
    ethnicity = models.StringField(
        label="Are you Hispanic or Latino/a?",
        choices=YES_NO + [PREFER_NOT],
        widget=widgets.RadioSelectHorizontal,
    )
    year_in_school = models.StringField(
        label="What is your year in school?",
        choices=['First year', 'Second year', 'Third year', 'Fourth year or above', 'Graduate student', 'Not a student'],
        widget=widgets.RadioSelect,
    )
    major = models.StringField(
        label="What is your major (or intended major)?",
        doc="One of survey/majors.py MAJOR_OPTIONS (GSU majors, 'Undecided', or 'Other')",
    )
    major_other = models.StringField(
        label="Please type your major (optional)",
        blank=True,
        doc="Optional, shown only if major is 'Other' (blank otherwise)",
    )
    country_of_origin = models.StringField(
        label="In which country did you grow up?",
        doc="One of survey/places.py COUNTRY_OPTIONS (or 'Other')",
    )
    country_other = models.StringField(
        label="Please type the country (optional)",
        blank=True,
        doc="Optional, shown only if country_of_origin is 'Other' (blank otherwise)",
    )
    state_of_origin = models.StringField(
        label="In which state or territory did you grow up?",
        blank=True,
        doc="One of survey/places.py STATE_OPTIONS; asked (and required) only if country_of_origin is "
            "'United States' (blank otherwise)",
    )

    # --- Giving background ---
    donated_past_year = models.StringField(
        label="In the past 12 months, have you donated money to a charity or nonprofit?",
        choices=YES_NO, widget=widgets.RadioSelectHorizontal,
    )
    volunteered_past_year = models.StringField(
        label="In the past 12 months, have you volunteered for a charity or nonprofit?",
        choices=YES_NO, widget=widgets.RadioSelectHorizontal,
    )
    worked_at_nonprofit = models.StringField(
        label="Have you ever worked or interned at a nonprofit organization?",
        choices=YES_NO, widget=widgets.RadioSelectHorizontal,
    )
    relative_at_nonprofit = models.StringField(
        label="Do you have a close relative who works in the nonprofit sector?",
        choices=YES_NO, widget=widgets.RadioSelectHorizontal,
    )
    connection_1 = make_connection_field(1)
    connection_2 = make_connection_field(2)
    connection_3 = make_connection_field(3)
    connection_4 = make_connection_field(4)
    connection_5 = make_connection_field(5)
    connection_6 = make_connection_field(6)
    connection_7 = make_connection_field(7)
    connection_8 = make_connection_field(8)
    connection_explain_1 = make_connection_explain_field(1)
    connection_explain_2 = make_connection_explain_field(2)
    connection_explain_3 = make_connection_explain_field(3)
    connection_explain_4 = make_connection_explain_field(4)
    connection_explain_5 = make_connection_explain_field(5)
    connection_explain_6 = make_connection_explain_field(6)
    connection_explain_7 = make_connection_explain_field(7)
    connection_explain_8 = make_connection_explain_field(8)

    # --- Beliefs ---
    religiosity = models.StringField(
        label="How often do you attend religious services?",
        choices=['Never', 'Less than once a year', 'A few times a year', 'Once or twice a month',
                 'Once a week or more', PREFER_NOT],
        widget=widgets.RadioSelect,
    )
    political_ideology = models.IntegerField(
        label="How would you describe your political views?",
        choices=[
            [1, '1 - Very liberal'], [2, '2'], [3, '3'], [4, '4 - Moderate'], [5, '5'], [6, '6'],
            [7, '7 - Very conservative'], [-1, PREFER_NOT],
        ],
        widget=widgets.RadioSelect,
        doc="1 = very liberal ... 7 = very conservative; -1 = prefer not to say",
    )
    trust_charities = models.IntegerField(
        label="How much do you agree: \"Most charities use donations well.\"",
        # the 'Strongly disagree' / 'Strongly agree' end labels are placed in GivingAndBeliefs.html
        choices=AGREE_SCALE,
        widget=widgets.RadioSelectHorizontal,
        doc="1 = strongly disagree, 7 = strongly agree",
    )
    perceived_impact = models.IntegerField(
        label="How much do you agree: \"One can make a difference by donating money.\"",
        choices=AGREE_SCALE,
        widget=widgets.RadioSelectHorizontal,
        doc="1 = strongly disagree, 7 = strongly agree (adapted from Erlandsson et al. 2018; 'big' removed)",
    )


def connection_fields():
    return [f'connection_{k}' for k in range(1, len(C.CHARITY_NAMES) + 1)]


def connection_explain_fields():
    return [f'connection_explain_{k}' for k in range(1, len(C.CHARITY_NAMES) + 1)]


# PAGES
def match_option(text, options):
    """The entry in options matching what was typed (ignoring case and extra spaces), or None."""
    key = ' '.join((text or '').split()).lower()
    return next((m for m in options if m.lower() == key), None)


def match_major(text):
    return match_option(text, MAJOR_OPTIONS)


class AboutYou(Page):
    form_model = 'player'
    form_fields = ['age', 'gender', 'race', 'ethnicity', 'year_in_school', 'major', 'major_other',
                   'country_of_origin', 'country_other', 'state_of_origin']

    @staticmethod
    def vars_for_template(player: Player):
        return dict(major_options=MAJOR_OPTIONS, country_options=COUNTRY_OPTIONS, state_options=STATE_OPTIONS,
                    other_option=OTHER, united_states=UNITED_STATES)

    @staticmethod
    def error_message(player: Player, values):
        errors = {}
        if match_major(values['major']) is None:
            errors['major'] = "Please choose a major from the list, or choose 'Other'."
        country = match_option(values['country_of_origin'], COUNTRY_OPTIONS)
        if country is None:
            errors['country_of_origin'] = "Please choose a country from the list, or choose 'Other'."
        elif country == UNITED_STATES and match_option(values['state_of_origin'], STATE_OPTIONS) is None:
            errors['state_of_origin'] = "Please choose a state or territory from the list."
        if errors:
            return errors

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # store the lists' exact spelling, and drop the text of hidden boxes
        player.major = match_major(player.major)
        if player.major != OTHER:
            player.major_other = ''
        player.country_of_origin = match_option(player.country_of_origin, COUNTRY_OPTIONS)
        if player.country_of_origin != OTHER:
            player.country_other = ''
        if player.country_of_origin == UNITED_STATES:
            player.state_of_origin = match_option(player.state_of_origin, STATE_OPTIONS)
        else:
            player.state_of_origin = ''


class GivingAndBeliefs(Page):
    form_model = 'player'

    @staticmethod
    def get_form_fields(player: Player):
        return (['donated_past_year', 'volunteered_past_year', 'worked_at_nonprofit', 'relative_at_nonprofit']
                + connection_fields() + connection_explain_fields()
                + ['religiosity', 'political_ideology', 'trust_charities', 'perceived_impact'])

    @staticmethod
    def vars_for_template(player: Player):
        return dict(connections=list(zip(connection_fields(), C.CHARITY_NAMES, connection_explain_fields())))

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # the text box is hidden unless 'Yes' is chosen; drop any text typed before switching to 'No'
        for answer, explain in zip(connection_fields(), connection_explain_fields()):
            if getattr(player, answer) != 'Yes':
                setattr(player, explain, '')


page_sequence = [AboutYou, GivingAndBeliefs]
