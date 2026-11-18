from os import environ

SESSION_CONFIGS = [
    dict(
        name='charity_giving',
        # rounds 1-2 ('baseline'): charity selection, then the C&G crowd-out round and the standard
        # round with the selected charity, in random order;
        # round 3 ('charity'): the treatment round, always last
        display_name="Baseline giving (2 rounds, random order) + charity treatment round",
        app_sequence=['baseline', 'charity', 'survey', 'payment'],
        num_demo_participants=20,
        endowment=10.00,
    ),
]

# if you set a property in SESSION_CONFIG_DEFAULTS, it will be inherited by all configs
# in SESSION_CONFIGS, except those that explicitly override it.
# the session config can be accessed from methods in your apps as session.config,
# e.g. session.config['participation_fee']

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=1.00, participation_fee=0.00, doc=""
)

ROOMS = [
    dict(
        name='lab',
        display_name="Experimental Economics Lab",
        # No participant_label_file: any computer can join, with or without a label in the URL.
        # If the lab script adds ?participant_label=<computer name>, oTree still records it.
        # To restrict the room to known computers again, uncomment the line below and put the
        # lab's computer names in _rooms/lab.txt (one per line).
        # participant_label_file='_rooms/lab.txt',
    ),
]

PARTICIPANT_FIELDS = [
    'baseline_order',         # set in baseline: task order for rounds 1-2, ['crowdout', 'standard'] or reversed
    'chosen_charity',         # set in baseline: charity picked on the selection page (k in baseline.C.CHARITIES)
    'crowdout_passed',        # set in baseline: amount passed in the crowdout (C&G) round
    'crowdout_earnings',      # set in baseline: amount kept in the crowdout round
    'standard_passed',        # set in baseline: amount passed in the standard round
    'standard_earnings',      # set in baseline: amount kept in the standard round
    'treatment',              # set in charity: neutral / statistics / positive / negative
    'charity_earnings',       # set in charity: endowment minus the selected donation
    'charity_donations',      # set in charity: list of (charity name, amount), one per decision
    'charity_selected',       # set in charity: (name, amount) of the one decision that counts
    'paying_round',           # set in payment: 1, 2, or 3
]
SESSION_FIELDS = []

# ISO-639 code
# for example: de, fr, ja, ko, zh-hans
LANGUAGE_CODE = 'en'

# e.g. EUR, GBP, CNY, JPY
REAL_WORLD_CURRENCY_CODE = 'USD'
# False = amounts are shown in dollars ($10.00) rather than points
USE_POINTS = False

ADMIN_USERNAME = 'admin'
# for security, best to set admin password in an environment variable
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD')

DEMO_PAGE_INTRO_HTML = """ """

SECRET_KEY = 'kZ9tLBPu5uQyGIzQj3btKeV2wAb-kzF9tiH4XlPC'
