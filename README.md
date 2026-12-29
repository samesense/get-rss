# get-rss

Use Hugging Face smolagents to grab RSS links from any journal

Here's a python script to find the RSS url on any journal website. It leverages [smolagents](https://huggingface.co/docs/smolagents/en/index) and meta-llama/Llama-3.3-70B-Instruct. The journal’s HTML is pulled with a custom smolagent tool powered by Playwright. Html parsing is handled by smolagents given access to Beautiful Soup (bs4).  

### Install

Python 3.12 or newer is required. Install the locked runtime dependencies:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
playwright install firefox
```

The dependency list includes only the packages used by this CLI and their dependencies.
Local model training, Gradio, and LiteLLM extras are not required.

### Usage

```
# tool setup
hf auth login # auth and save hugging face token
playwright install firefox # browser automation

python get_rss.py https://www.nature.com/cgt/
# or
python get_rss.py https://www.nature.com/cgt/ --model "meta-llama/Llama-3.3-70B-Instruct"
# see run.sh
```

### Testing

```sh
python -m pip install --require-hashes -r requirements-dev.txt
pytest
# Live tests require Hugging Face credentials and internet access:
pytest -m integration
```

### Updating dependencies

Before merging a Dependabot pip update, regenerate and commit both lockfiles
using the following commands in order. Dependabot uses `pip-compile`, which
may omit pins needed on other platforms or Python versions.

```sh
uv pip compile --upgrade --universal --python-version 3.12 --generate-hashes requirements.in -o requirements.txt
uv pip compile --upgrade --universal --python-version 3.12 --generate-hashes requirements-dev.in -o requirements-dev.txt
```

The current Pillow release (13.0.0), required by smolagents, remains affected by
[GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9).
This concerns integer division/modulo in Pillow ImageMath; the RSS CLI does not
call ImageMath. The advisory remains open until Pillow releases a fix.
