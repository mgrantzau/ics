import unittest
from datetime import date
import generate_ics as parser


class ParserRegressionTests(unittest.TestCase):
    def test_em_names_and_simultaneous_matches(self):
        competition = 'EM i POL, ROU, CZE, SVK, TUR - Indl. runde'
        lines = []
        for left, right, channel in [('Tjekkiet', 'Kroatien', 'TV2 Play'),
                                     ('Tyskland', 'Serbien', 'TV2 Sport')]:
            lines += ['Søndag 6. dec.', 'kl. 18:00', competition,
                      left, '-', right, 'afspilles på ' + channel,
                      'Søndag 6. dec.', 'kl. 18:00', left + ' - ' + right,
                      competition, 'afspilles på ' + channel]
        blocks = parser.extract_date_time_blocks(lines, today=date(2026, 12, 6))
        candidates = parser.deduplicate_candidates([
            parser.block_to_candidate(*block) for block in blocks])
        self.assertEqual(len(candidates), 2)
        self.assertEqual({c.summary for c in candidates},
                         {'Tjekkiet - Kroatien', 'Tyskland - Serbien'})
        self.assertTrue(all(c.description == competition for c in candidates))

    def test_team_name_with_separator(self):
        candidate = parser.block_to_candidate(date(2026, 10, 22), (18, 45), [
            'Champions League', 'OTP Bank - PICK Szeged (HUN)', '-', 'GOG',
            'afspilles på TV3'])
        self.assertEqual(candidate.summary, 'OTP Bank - PICK Szeged (HUN) - GOG')

    def test_year_rollover_and_responsive_duplicates(self):
        lines = []
        for label in ['Tirsdag 29. dec.', 'Tirsdag 29. dec.',
                      'Lørdag 2. jan.', 'Lørdag 2. jan.', 'Lørdag 20. feb.']:
            lines += [label, 'kl. 16:00', 'A - B', 'afspilles på TV2']
        blocks = parser.extract_date_time_blocks(lines, today=date(2026, 12, 6))
        self.assertEqual([b[0] for b in blocks], [date(2026, 12, 29)] * 2 +
                         [date(2027, 1, 2)] * 2 + [date(2027, 2, 20)])

    def test_january_run_can_include_previous_december(self):
        blocks = parser.extract_date_time_blocks([
            'Tirsdag 29. dec.', 'kl. 16:00', 'A - B',
            'Lørdag 2. jan.', 'kl. 16:00', 'C - D'], today=date(2027, 1, 1))
        self.assertEqual([b[0] for b in blocks],
                         [date(2026, 12, 29), date(2027, 1, 2)])


if __name__ == '__main__':
    unittest.main()
