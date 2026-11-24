from otree.api import Currency as cu, expect, Bot, SubmissionMustFail
from . import *


class PlayerBot(Bot):
    def play_round(self):
        about = dict(
            age=20, gender='Woman', race='Asian', ethnicity='No', year_in_school='Second year',
            major='Economics', major_other='', country_of_origin='United States', country_other='',
            state_of_origin='Georgia',
        )
        yield SubmissionMustFail(AboutYou, dict(about, age=12))  # below minimum age
        # majors and countries must come from the list (or 'Other')
        yield SubmissionMustFail(AboutYou, dict(about, major='Basket weaving'))
        yield SubmissionMustFail(AboutYou, dict(about, country_of_origin='Atlantis'))
        # United States: a state from the list is required
        yield SubmissionMustFail(AboutYou, dict(about, state_of_origin=''))
        yield SubmissionMustFail(AboutYou, dict(about, state_of_origin='Ontario'))
        # case and extra spaces are forgiven; the list's spelling is stored.
        # 'Other' text is dropped when another option is chosen.
        if self.participant.id_in_session % 2:
            yield AboutYou, dict(about, major='  economics ', major_other='typed, then changed',
                                 country_of_origin='united states', state_of_origin=' new york')
            expect(self.player.country_of_origin, 'United States')
            expect(self.player.state_of_origin, 'New York')
        else:
            # outside the US the state is not asked (text typed before switching is dropped)
            yield AboutYou, dict(about, major='  economics ', major_other='typed, then changed',
                                 country_of_origin='mexico', state_of_origin='Georgia')
            expect(self.player.country_of_origin, 'Mexico')
            expect(self.player.state_of_origin, '')
        expect(self.player.country_other, '')
        expect(self.player.age, 20)
        expect(self.player.major, 'Economics')
        expect(self.player.major_other, '')

        answers = dict(
            donated_past_year='Yes', volunteered_past_year='No', worked_at_nonprofit='No', relative_at_nonprofit='Yes',
            religiosity='Never', political_ideology=4, trust_charities=5, perceived_impact=6,
        )
        connections = {f: 'No' for f in connection_fields()}
        connections['connection_1'] = 'Yes'
        connections['connection_2'] = 'Yes'
        # the explanation is optional: connection_2 is 'Yes' with no explanation
        explanations = {f: '' for f in connection_explain_fields()}
        explanations['connection_explain_1'] = 'My cousin attended a similar program.'
        # text typed before switching to 'No' is dropped
        explanations['connection_explain_3'] = 'typed, then switched to No'
        # connection questions are required for every charity shown
        yield SubmissionMustFail(GivingAndBeliefs, dict(answers, **explanations))
        # perceived_impact is required
        yield SubmissionMustFail(GivingAndBeliefs, dict(answers, perceived_impact=None, **connections, **explanations))
        yield GivingAndBeliefs, dict(answers, **connections, **explanations)
        expect(self.player.connection_1, 'Yes')
        expect(self.player.connection_explain_1, 'My cousin attended a similar program.')
        expect(self.player.connection_explain_2, '')
        expect(self.player.connection_explain_3, '')
        expect(self.player.political_ideology, 4)
        expect(self.player.perceived_impact, 6)
