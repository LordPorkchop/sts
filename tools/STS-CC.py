import argparse
import os
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-nr", "--non-recursive", dest="recursive", action="store_false", default=True, required=False)

if __name__ == "__main__":
    main()