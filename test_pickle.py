# Tests for pickle. T1 to T6 test requirements R1 to R6 in report.md. Run: python -m unittest -v
import json
import math
import pickle
import struct
import types
import unittest
import hashes
import os
import subprocess
import sys

# T1: the same input always gives the same hash
class T1_same_hash_twice(unittest.TestCase):

    def test_new_objects_each_time(self):
        first = hashes.all_hashes()                          # make all IDs once
        second = hashes.all_hashes()                         # make them again from new inputs
        self.assertEqual(first, second)                      # both times must be the same

    def test_same_object_twice(self):
        cases = hashes.make_cases()                          # get the 9 inputs
        for name in cases:                                   # go through them one by one
            value = cases[name]
            first = hashes.pickle_hash(value)                # ID the first time
            second = hashes.pickle_hash(value)               # ID the second time
            self.assertEqual(first, second, name)            # must be the same, else show name

# T2: same hash on every OS and Python version (CI runs this on 15 setups)
class T2_same_hash_everywhere(unittest.TestCase):

    def test_matches_correct_hashes(self):
        text = hashes.JSON_FILE.read_text()                  # read the saved file
        correct = json.loads(text)                           # text -> {"float": "28a3...", ...}
        today = hashes.all_hashes()                          # make the IDs now
        self.assertEqual(today, correct)                     # today's IDs must match the saved ones

# T3: every float comes back with exactly the same bits
class T3_floats_exact(unittest.TestCase):

    def test_floats_are_bit_exact(self):
        cases = hashes.make_cases()                          # get the 9 inputs
        for name in cases:                                   # go through them one by one
            if name.startswith("float"):                     # only the floats
                value = cases[name]
                data = pickle.dumps(value, hashes.PROTOCOL)  # object -> pickle bytes
                back = pickle.loads(data)                    # pickle bytes -> object
                before = struct.pack(">d", value)            # the 8 bytes of the float before
                after = struct.pack(">d", back)              # the 8 bytes after loading
                self.assertEqual(before, after, name)        # every byte must be the same

# T4: a list that contains itself survives a round trip
class T4_recursive_list(unittest.TestCase):

    def test_recursive_list(self):
        cases = hashes.make_cases()                          # get the 9 inputs
        value = cases["recursive_list"]                      # [1, 2, [...]]
        data = pickle.dumps(value, hashes.PROTOCOL)          # object -> pickle bytes
        back = pickle.loads(data)                            # pickle bytes -> object
        first_two = back[0:2]                                # the first two items
        self.assertEqual(first_two, [1, 2])                  # are still 1, 2
        self.assertIs(back[2], back)                         # third item is still the list itself

# T5: unpickling gives back the same value
class T5_loads_same_value(unittest.TestCase):

    def test_loads_gives_same_value(self):
        cases = hashes.make_cases()                          # get the 9 inputs
        for name in cases:                                   # go through them one by one
            if name == "recursive_list":                     # skip it: == on it never ends,
                continue                                     # T4 checks it instead
            value = cases[name]
            data = pickle.dumps(value, hashes.PROTOCOL)      # object -> pickle bytes
            back = pickle.loads(data)                        # pickle bytes -> object
            if name == "float_nan":                          # nan is never equal to itself,
                is_nan = math.isnan(back)                    # so only check it is still nan
                self.assertTrue(is_nan)
            else:
                self.assertEqual(back, value, name)          # loaded input must equal the original

# T6: equal objects built in different ways give different pickles
class T6_equal_but_different_pickle(unittest.TestCase):

    # Checks: first == second, but their IDs are different
    def check(self, first, second):
        self.assertEqual(first, second)                      # the two inputs are equal
        first_hash = hashes.pickle_hash(first)               # ID of the first
        second_hash = hashes.pickle_hash(second)             # ID of the second
        self.assertNotEqual(first_hash, second_hash)         # but the IDs are different

    def test_dict_order(self):
        first = {1: 0, 9: 0}                                 # key 1 added first
        second = {9: 0, 1: 0}                                # key 9 added first
        self.check(first, second)

    def test_shared_and_copied_strings(self):
        word = "pickle"                                      # one string
        copy = "".join(["pic", "kle"])                       # same text, but a new string
        first = (word, word)                                 # the same string twice
        second = (word, copy)                                # a string and its copy
        self.check(first, second)

    def test_attribute_order(self):
        x_first = types.SimpleNamespace(x=1, y=2)            # x is set first
        y_first = types.SimpleNamespace(y=2, x=1)            # y is set first
        self.check(x_first, y_first)


# T7: set serialization can differ between processes
class T7_set_hash_randomization(unittest.TestCase):

    def test_set_hash_changes_with_hash_seed(self):
        code = (
            "import hashlib, pickle\n"
            'value = {"apple", "banana", "cherry", "date", '
            '"elderberry", "fig", "grape", "honeydew"}\n'
            f"data = pickle.dumps(value, protocol={hashes.PROTOCOL})\n"
            "print(hashlib.sha256(data).hexdigest())\n"
        )

        def hash_for_seed(seed):
            env = os.environ.copy()
            env["PYTHONHASHSEED"] = str(seed)

            result = subprocess.run(
                [sys.executable, "-c", code],
                env=env,
                check=True,
                capture_output=True,
                text=True
            )
            return result.stdout.strip()

        first_hash = hash_for_seed(1)
        second_hash = hash_for_seed(2)

        self.assertNotEqual(
            first_hash,
            second_hash,
            "Set serialization did not change with different hash seeds"
        )


# T8: shared references survive a round trip
class T8_shared_references(unittest.TestCase):

    def test_shared_reference_preserved(self):
        shared = [1, 2, 3]

        original = (shared, shared)

        data = pickle.dumps(original, hashes.PROTOCOL)
        back = pickle.loads(data)

        self.assertEqual(back[0], [1, 2, 3])
        self.assertEqual(back[1], [1, 2, 3])

        self.assertIs(
            back[0],
            back[1],
            "The shared reference was not preserved"
        )


if __name__ == "__main__":                                   # only when run as a file
    unittest.main()                                          # run all the tests
