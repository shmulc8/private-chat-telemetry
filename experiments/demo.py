"""Demonstrate the parser on generated values without saving a HAR."""

import json
from analyzer import analyze_har
from fixtures import har

if __name__ == "__main__":
    print("Synthetic parser example only. See evidence/ for measured counts.")
    print(json.dumps(analyze_har(har()), indent=2))
