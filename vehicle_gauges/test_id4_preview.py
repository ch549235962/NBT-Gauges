import unittest

from .id4_preview import gauge_preview


class ID4PreviewTests(unittest.TestCase):
    def test_engine_page_keeps_three_independent_readings_on_one_page(self):
        dials = gauge_preview('engine', coolant=92, oil=None, boost=0.8)['dials']
        self.assertEqual([dial['slot'] for dial in dials], ['left', 'center', 'right'])
        self.assertEqual([dial['reading'] for dial in dials], [92, None, 0.8])
        self.assertEqual([dial['needle_fraction'] for dial in dials], [0.52, None, 0.4])

    def test_adding_boost_preserves_the_coolant_reading_across_pages(self):
        coolant, oil = gauge_preview('temperature', coolant=92, oil=108)['dials']
        boost, repeated_coolant = gauge_preview('boost', coolant=92, boost=0.8)['dials']

        self.assertEqual(coolant['needle_fraction'], 0.52)
        self.assertAlmostEqual(oil['needle_fraction'], 68 / 120)
        self.assertEqual(boost['unit'], 'bar')
        self.assertEqual(boost['needle_fraction'], 0.4)
        self.assertEqual(repeated_coolant, dict(coolant, slot='right'))

    def test_missing_boost_differs_from_zero_and_needle_saturates_at_limits(self):
        for reading, position in ((None, None), (0, 0), (-0.2, 0), (2.1, 1)):
            with self.subTest(reading=reading):
                boost = gauge_preview('boost', boost=reading)['dials'][0]
                self.assertEqual(boost['reading'], reading)
                self.assertEqual(boost['needle_fraction'], position)

    def test_nonfinite_input_has_no_needle_position(self):
        for reading in (float('nan'), float('inf'), float('-inf')):
            with self.subTest(reading=reading), self.assertRaises(ValueError):
                gauge_preview('boost', boost=reading)
