import unittest

from frame_utils import should_process_frame, should_run_inference


class ShouldRunInferenceTests(unittest.TestCase):
    def test_runs_when_no_previous_run(self):
        self.assertTrue(should_run_inference(None, 0.0, 0.2))

    def test_skips_when_interval_has_not_elapsed(self):
        self.assertFalse(should_run_inference(1.0, 1.1, 0.2))

    def test_runs_when_interval_has_elapsed(self):
        self.assertTrue(should_run_inference(1.0, 1.3, 0.2))


class ShouldProcessFrameTests(unittest.TestCase):
    def test_processes_every_frame_when_interval_is_one(self):
        self.assertTrue(should_process_frame(3, 1))

    def test_skips_non_matching_frames(self):
        self.assertFalse(should_process_frame(1, 2))

    def test_processes_on_matching_frame(self):
        self.assertTrue(should_process_frame(2, 2))


if __name__ == "__main__":
    unittest.main()
