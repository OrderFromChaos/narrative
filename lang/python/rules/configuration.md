## Configuration

Take a setting from the first source of this list that fits the setting:

1. **A config file tracked in the repo**, parsed into a frozen dataclass. Put each deployment
   setting in this file, except a secret or a DB URL (item 3). (R3a-02)

2. **CLI arguments** for inputs of a batch tool invoked by hand, parsed with `argparse`.

3. **Environment** for secrets and DB URLs, via `python-decouple`. Don't read `os.environ` directly. (R2-06)

4. **`ALL_CAPS` constants** for a tuning setting that is the same in each deployment.
