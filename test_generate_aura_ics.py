import unittest
from generate_aura_ics import calendar, records, window


def sample(**changes):
    row = dict(id=391, startDate='2026-12-07T00:00:00', endDate='2026-12-08T00:00:00', affected='8270 Højbjerg, 8310 Tranbjerg J', information='Servicevinduet er fra kl. 23:00 til kl. 06:00.\nGenstart fiberboks, router.', cause='Opdatering af software.', isWorkScheduled=True, isCompleted=False, lastEditedDate='2026-11-19T07:11:50.1259871')
    row.update(changes)
    return row


class AuraTests(unittest.TestCase):
    def test_overnight_and_timezone(self):
        start, end = window(sample())
        self.assertEqual(start.isoformat(), '2026-12-07T23:00:00+01:00')
        self.assertEqual(end.isoformat(), '2026-12-08T06:00:00+01:00')
        self.assertEqual((end-start).total_seconds(), 7*3600)

    def test_filter(self):
        content, count = calendar([sample(), sample(id=2, affected='8260 Viby'), sample(id=3, isCompleted=True), sample(id=4, isWorkScheduled=False)])
        self.assertEqual(count, 1)
        self.assertIn('TRANSP:TRANSPARENT', content)
        self.assertIn('X-MICROSOFT-CDO-BUSYSTATUS:FREE', content)
        self.assertIn('SUMMARY:Aura planlagt afbrydelse (Opdatering af software.)', content)
        self.assertIn('DTSTART;TZID=Europe/Copenhagen:20261207T230000', content)
        self.assertIn(r'\nGenstart fiberboks\, router.', content.replace('\r\n ', ''))

    def test_no_guessing(self):
        for changes in [dict(information='Tid ukendt'), dict(endDate=None), dict(endDate='2026-12-07T00:00:00'), dict(cause='')]:
            with self.subTest(changes=changes), self.assertRaises((ValueError, TypeError)):
                calendar([sample(**changes)])
        with self.assertRaises(ValueError):
            records('<html>Temporarily unavailable</html>')

    def test_stable_and_utf8_folding(self):
        content, _ = calendar([sample(information=sample()['information'] + ' ø'*100)])
        self.assertEqual(content, calendar([sample(information=sample()['information'] + ' ø'*100)])[0])
        self.assertTrue(all(len(line.encode()) <= 75 for line in content.split('\r\n')))
        self.assertIn('BEGIN:VTIMEZONE', content)

    def test_empty_valid_calendar(self):
        content, count = calendar([sample(affected='8680 Ry')])
        self.assertEqual(count, 0)
        self.assertNotIn('BEGIN:VEVENT', content)


if __name__ == '__main__':
    unittest.main()
