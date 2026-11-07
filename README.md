# Gaming Industry Analysis Project

This is a data analytics project that aims to analyze the current state
of the gaming industry and highlight its trends.

If you got this repository as a zip file, refer to the
[Github Repo](https://github.com/pi4erd/gaming-industry-analysis)
for more complete information about the status and changes, of the project.
Most changes will be tracked in the `Releases` tab of the github repository.

See [Project Charter](project_charter.txt) for more information about
operational definitions and goals of this project.

## Reproduction

To reproduce the project follow these steps:
 1. In this repository, create a .env with `KAGGLE_API_TOKEN` set to your
 Kaggle token.
 2. Run `uv run src/pipeline.py`. This should run the complete reproducible
 pipeline. Preferrably, use the latest version of `uv`, (my version `uv 0.13.6`).
 
The pipeline should run the complete analysis and loading together, and stop if
any step fails.

## AI usage

This project uses AI mainly as a helper and for help
with wording in English. The full notice is in [AI Usage](AI_USAGE.md)

## Structure

The project uses Python as a primary programming language.
The structure is as follows:
 - `datasets/` - contains datasets that will be used for analysis.
 - `src/` - contains scripts and notebooks (code) that will be used for
 analysis.
 - `pyproject.toml` - a definition of the project as a python package. Used
 for dependency management.

## License

Primary license for this project is [`AGPL-3.0-only`](LICENSE.txt).

Dataset license acknowledgements are in dataset
[README](datasets/raw/README.md) and in [NOTICE](NOTICE).
