"""A CLI application for interacting with the Postcode API."""

from argparse import ArgumentParser
from postcode_functions import get_postcode_completions, validate_postcode


def parse_arguments() -> Namespace:
    """Takes the arguements from the CL"""
    """Builds the parser and returns the arguments
     the user provided"""
    parser = ArgumentParser(
        description="postcode validater/ completer")
    parser.add_argument(
        "--mode", "-m", help="only accepts validate or complete", required=True, type=str)
    parser.add_argument(
        "postcode",  help="optional argument for whether to export or not", type=str)
    return parser.parse_args()


def main():
    """Using the CL arguments it will either validate a
    post code or output a list of 5 complete post codes
    from the user's input"""
    args = parse_arguments()
    post_code = args.postcode.strip()
    mode = args.mode.strip()
    while mode.lower() not in ["validate", "complete"]:
        mode = input("You must chose either(validate/complete)")
        mode.lower()
    if mode == "validate":
        if validate_postcode(post_code):
            return f"{post_code.upper().strip()} is a valid postcode."
        else:
            return f"{post_code.upper().strip()} is not a valid postcode."
    elif mode == "complete":
        completions = get_postcode_completions(post_code, 5)
        if completions == None:
            return f"No matches for {post_code.upper()}."
        poss_postcodes = ""
        for i in range(len(completions)):
            poss_postcodes += f"{completions[i]}\n"
        return poss_postcodes[:-1]


if __name__ == "__main__":
    print(main())
