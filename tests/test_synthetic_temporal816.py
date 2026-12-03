import unittest
from swing_trading.synthetic_temporal809 import walk_samples816
from test_synthetic_temporal809 import day
from test_synthetic_temporal811 import sample811
from test_synthetic_temporal815 import walk815


class WalkSamples816Tests(unittest.TestCase):
    def test_train_purge_and_nonrepeated_scores(self):
        samples = (sample811("train",0,1),sample811("purge",1,2),
                   sample811("score1",3,4),sample811("score2",6,7),
                   sample811("holdout",10,11))
        result = walk_samples816(walk815(),samples,day(9))
        self.assertEqual(result[0].train_ids,("train",))
        self.assertEqual(result[0].score_ids,("score1",))
        self.assertEqual(result[0].purged_ids,("purge",))
        self.assertEqual(result[1].score_ids,("score2",))
        self.assertNotIn("holdout",result[1].train_ids+result[1].score_ids+result[1].purged_ids)
        with self.assertRaises(ValueError):
            walk_samples816(walk815(),samples,day(8))
