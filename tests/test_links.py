"""kit/links.json and kit/links.py: where each key comes from, the referral note and the consulting offer."""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

import pytest

from kit import config, links

ROOT = Path(__file__).resolve().parents[1]
DATA = links.load()
TOOLS = DATA["tools"]
REFERRALS = [tool for tool in TOOLS if tool["referral"]]
SKILLS = ROOT / ".claude" / "skills"


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


@pytest.fixture
def opened(monkeypatch):
    pages = []
    monkeypatch.setattr(links, "open_page", lambda url: pages.append(url) or True)
    return pages


# --- the data -------------------------------------------------------------------------------------------------


def test_every_key_the_kit_knows_has_one_tool_and_every_page_is_https():
    keys = [key for tool in TOOLS for key in tool["keys"]]
    assert sorted(keys) == sorted(config.KEYS)
    pages = [tool[name] for tool in TOOLS for name in ("sign_up", "key_page")] + [DATA["help"]["site"]]
    for page in pages:
        assert urlparse(page).scheme == "https" and urlparse(page).netloc, page
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", DATA["checked"])


def test_the_referral_note_names_every_referral_tool_and_says_what_it_means():
    note = DATA["referral_note"]
    assert {tool["id"] for tool in REFERRALS} == {"apify", "zernio"}
    for tool in TOOLS:
        assert (tool["name"] in note) == tool["referral"], tool["name"]
    assert "referral links" in note and "commission" in note and "nothing extra" in note


def test_the_kit_itself_never_calls_a_service_through_a_referral_link():
    """The links are for a person signing up. Code that calls a service uses its plain API address."""
    marks = [tool["sign_up"] for tool in REFERRALS]
    for path in [*(ROOT / "kit").rglob("*.py"), *(ROOT / "bin").glob("*.py"), *SKILLS.rglob("*.py")]:
        text = path.read_text(encoding="utf-8")
        assert not [mark for mark in marks if mark in text], path


@pytest.mark.parametrize("name", ["README.md", "ONBOARDING.md", ".env.example"])
def test_a_page_that_shows_a_referral_link_says_so(name):
    text = read(name)
    for tool in REFERRALS:
        assert tool["sign_up"] in text, f"{name} links {tool['name']} through the sign-up page in links.json"
    assert "referral links" in text and "commission" in text and "nothing extra" in text
    first = min(text.index(tool["sign_up"]) for tool in REFERRALS)
    assert text.index("referral links") < first, "the note comes before the first link"


@pytest.mark.parametrize("name", ["README.md", "ONBOARDING.md", "CLAUDE.md", "THIRD_PARTY.md", ".env.example"])
def test_no_page_links_a_referral_tool_another_way(name):
    """One sign-up address for each tool, so a change in links.json has one thing to match."""
    for url in re.findall(r"https?://[^\s)\"'`>]+", read(name)):
        host = urlparse(url).netloc
        for tool in REFERRALS:
            if host.endswith((f"{tool['id']}.com", f"{tool['id']}.link")):
                assert url.rstrip(".,") in (tool["sign_up"], tool["key_page"]), url


# --- the consulting offer -------------------------------------------------------------------------------------


def test_the_offer_closes_the_readme_and_is_named_near_its_top():
    text = read("README.md")
    last = text[text.rindex("\n## ") :]
    assert last.startswith("\n## Work with me\n")
    for words in ("consulting", "set it up with you", "for your business", DATA["help"]["site"]):
        assert words in last, words
    assert "(#work-with-me)" in text[: text.index("\n## What's included")]


def test_the_offer_is_in_the_setup_skill_the_guide_and_the_instructions():
    skill = (SKILLS / "onboard" / "SKILL.md").read_text(encoding="utf-8")
    assert "## If they want it done for them" in skill and "python3 -m kit.links help" in skill
    for heading in ("### Step 1: Welcome", "### Step 10: Tour"):
        section = skill[skill.index(heading) :].split("\n### ", 1)[0].split("\n## ", 1)[0]
        assert "the person who built the kit" in section and "for their business" in section, heading
    assert DATA["help"]["site"] in read("ONBOARDING.md")
    assert "python3 -m kit.links help" in read("CLAUDE.md")


def test_the_skills_send_people_through_the_links_and_say_what_they_are():
    for name, tool in (("research", "apify"), ("post", "zernio")):
        text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        sentence = next(line for line in text.splitlines() if f"kit.links open {tool}" in line)
        assert "referral link, so say that too" in sentence, name
    onboard = (SKILLS / "onboard" / "SKILL.md").read_text(encoding="utf-8")
    section = onboard[onboard.index("## Accounts and keys") :].split("\n## ", 1)[0]
    assert "say that before you open one" in section
    assert "Never sign up, accept terms or enter a card for them" in section
    assert "Never open a page they did not ask for" in section


def test_every_links_command_in_the_docs_names_a_real_tool():
    pattern = re.compile(r"python3 -m kit\.links((?: (?:open|help|--key|<tool>|[a-z]+))*)")
    for path in [ROOT / "README.md", ROOT / "ONBOARDING.md", ROOT / "CLAUDE.md", *SKILLS.glob("*/SKILL.md")]:
        for found in pattern.findall(path.read_text(encoding="utf-8").replace("`", " ` ")):
            words = [word for word in found.split() if word not in ("open", "help", "--key", "<tool>")]
            assert all(links.find(word) for word in words), (path.name, found)


# --- the command ----------------------------------------------------------------------------------------------


def test_the_overview_lists_every_page_the_note_and_the_offer(capsys):
    assert links.main([]) == 0
    out = capsys.readouterr().out
    for tool in TOOLS:
        assert tool["sign_up"] in out and tool["key_page"] in out
    assert DATA["referral_note"] in out and DATA["help"]["offer"] in out and DATA["help"]["site"] in out


@pytest.mark.parametrize("name", ["apify", "Apify", "APIFY_TOKEN", "apify_token"])
def test_a_tool_is_found_by_its_name_or_its_key(name, capsys):
    assert links.main([name]) == 0
    out = capsys.readouterr().out
    assert "https://www.apify.com?fpr=8tekah (referral link)" in out and "APIFY_TOKEN=" in out
    assert DATA["referral_note"] in out


def test_a_tool_without_a_referral_link_prints_no_note(capsys):
    assert links.main(["elevenlabs"]) == 0
    assert "referral" not in capsys.readouterr().out


def test_open_opens_the_sign_up_page_and_says_it_is_a_referral_link(opened, capsys):
    assert links.main(["open", "zernio"]) == 0
    assert opened == [links.find("zernio")["sign_up"]]
    assert DATA["referral_note"] in capsys.readouterr().out


def test_open_with_key_opens_the_key_page_for_someone_who_has_an_account(opened, capsys):
    assert links.main(["open", "zernio", "--key"]) == 0
    assert opened == [links.find("zernio")["key_page"]]
    out = capsys.readouterr().out
    assert "referral" not in out and links.find("zernio")["key_steps"] in out


def test_help_prints_the_offer_and_opens_the_site_only_when_asked(opened, capsys):
    assert links.main(["help"]) == 0
    assert opened == [] and DATA["help"]["site"] in capsys.readouterr().out
    assert links.main(["open", "help"]) == 0
    assert opened == [DATA["help"]["site"]]


@pytest.mark.parametrize("argv", [["open"], ["nothing"], ["open", "nothing"], ["apify", "zernio"]])
def test_a_tool_that_is_not_there_opens_nothing_and_names_the_ones_that_are(argv, opened, capsys):
    assert links.main(argv) == 1
    assert opened == [] and "apify, zernio, elevenlabs, openai, gemini" in capsys.readouterr().out


def test_when_the_browser_does_not_open_the_page_is_printed(monkeypatch, capsys):
    monkeypatch.setattr(links, "open_page", lambda url: False)
    assert links.main(["open", "apify"]) == 1
    assert f"The page is {links.find('apify')['sign_up']}" in capsys.readouterr().out


def test_open_page_never_raises(monkeypatch):
    def missing(*args, **kwargs):
        raise FileNotFoundError("no open command")

    monkeypatch.setattr(links.subprocess, "run", missing)
    assert links.open_page("https://example.com") is False


# --- it runs before the kit is installed ----------------------------------------------------------------------


def test_it_uses_only_the_standard_library_and_python_39():
    source = read("kit/links.py")
    tree = ast.parse(source, feature_version=(3, 9))
    names = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {(node.module or "").split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert names <= set(sys.stdlib_module_names)


def test_it_runs_on_the_macs_own_python():
    python = "/usr/bin/python3" if Path("/usr/bin/python3").exists() else sys.executable
    done = subprocess.run([python, "-B", "-m", "kit.links", "apify"], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    assert "fpr=8tekah" in done.stdout


def test_the_file_is_plain_json_with_no_dashes():
    text = read("kit/links.json")
    assert json.loads(text) == DATA
    assert "—" not in text and "–" not in text
