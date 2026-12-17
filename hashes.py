# The test inputs and their sha256 pickle hashes.
# Run: python hashes.py   (saves the hashes to correct_hashes.json)
import hashlib
import json
import pathlib
import pickle
import types

PROTOCOL = 4                                                       # pickle version
JSON_FILE = pathlib.Path(__file__).parent / "correct_hashes.json"  # file with the correct IDs

# Makes the 9 test inputs
def make_cases():
    recursive = [1, 2]                                             # a normal list
    recursive.append(recursive)                                    # put it inside itself: [1, 2, [...]]
    cases = {
        "float": 0.1,                                              # a normal decimal number
        "float_negative_zero": -0.0,                               # zero with a minus sign
        "float_inf": float("inf"),                                 # infinity
        "float_nan": float("nan"),                                 # "not a number"
        "float_smallest": 5e-324,                                  # smallest number above 0
        "float_largest": 1.7976931348623157e308,                   # biggest number
        "dict": {"b": 1, "a": 2},                                  # a dict, keys not sorted
        "recursive_list": recursive,                               # the list from above
        "object": types.SimpleNamespace(x=1, y=2),                 # small object with x and y
    }
    return cases                                                   # give back all 9 inputs

# Turns one input into a pickle, then gives its short ID
def pickle_hash(obj):
    data = pickle.dumps(obj, PROTOCOL)                             # 0.1 -> b'\x80\x04...'
    hasher = hashlib.sha256(data)                                  # make a sha256 hasher from the bytes
    hash_id = hasher.hexdigest()                                   # -> "28a363968e72..."
    return hash_id                                                 # give back the ID

# Gives the ID of every input, with its name
def all_hashes():
    hashes = {}                                                    # empty dict for the IDs
    cases = make_cases()                                           # get the 9 inputs
    for name in cases:                                             # go through them one by one
        value = cases[name]
        hash_id = pickle_hash(value)
        hashes[name] = hash_id                                     # "float" -> "28a363968e72..."
    return hashes                                                  # {"float": "28a3...", "dict": "...", ...}

if __name__ == "__main__":
    hashes = all_hashes()                                          # get all IDs
    text = json.dumps(hashes, indent=2)                            # IDs -> text, one per line
    JSON_FILE.write_text(text)                                     # save the text in the file
    print("Saved correct_hashes.json")
