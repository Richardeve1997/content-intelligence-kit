# Content Intelligence Kit

## What it does

The kit is a set of skills for Claude Code and Codex that research, plan, edit, check and post short vertical videos (Reels, TikToks and Shorts) in your own brand and voice. You run it by talking to your agent inside this folder. Say "run my research" or "here's my raw take, edit it", and the skill for that job does the work. You never type a slash command.

The first conversation sets the kit up for you. It checks your Mac, learns your brand, your voice, your audience and the creators you want to learn from, and ends with a short test clip in your colours. Everything it learns about you lives in your own folder, `me/`, which kit updates never touch.

Want it set up with you, or customised for your business? I do that as consulting. See [Work with me](#work-with-me).

### See it in a talk

I demoed the whole system at a Claude community event in October 2026: research in Cowork, then a raw take edited in Claude Code. I've updated the slides since, and you can click through them online, with both demo recordings: [Building relationships and trust at scale](https://theaotp.com/talk/). The talk shows my own setup, which does more than this kit (see [Not included](#not-included)).

[![Four slides from the talk: the title, the eight-stage content loop, the research flow from inputs to a report, and the edit flow from a raw take to a Reel, with feedback written back into the skill.](docs/media/talk-slides.jpg)](https://theaotp.com/talk/)

## What's included

Version 1 has five parts (onboarding, research, the UI story and mini me video styles, and posting through Zernio), plus feedback and updates.

| Part | You say | You get | Skills |
| --- | --- | --- | --- |
| Onboarding | "set me up" | your brand, voice, audience, watch list and character files, a checked Mac, and a test clip in your brand | [`onboard`](.claude/skills/onboard/SKILL.md), which hands over to [`voice`](.claude/skills/voice/SKILL.md) and [`character`](.claude/skills/character/SKILL.md) |
| Research | "run my research", then "give me hooks for number 2" | a report on what is working for the creators you watch, with each video scored against that creator's usual engagement and a ranked list of ideas, then hook options for the idea you pick | [`research`](.claude/skills/research/SKILL.md) |
| UI story | "plan the video for number 2", then "here's my raw take, edit it" | talking points and a film guide in your voice, then the finished Reel made from your take | [`ui-story`](.claude/skills/ui-story/SKILL.md), then [`review`](.claude/skills/review/SKILL.md) |
| Mini me | "make number 3 a mini me video" | a narration in your voice, the voice-over, and a finished faceless Reel | [`mini-me`](.claude/skills/mini-me/SKILL.md), then [`review`](.claude/skills/review/SKILL.md) |
| Posting through Zernio | "post it everywhere tomorrow at 6pm" | a caption for each platform to approve, then the Reel scheduled on Instagram, TikTok, YouTube Shorts, Facebook, LinkedIn and X | [`post`](.claude/skills/post/SKILL.md) |
| Feedback | "the captions are too long, fix that going forward" | the fix, plus a rule in your rules file that every later video follows | each skill's Feedback step, and [`learnings`](.claude/skills/learnings/SKILL.md) to see or undo a rule |
| Update | "update the kit" | the latest kit files, with your own files left alone | [`update-kit`](.claude/skills/update-kit/SKILL.md) |

Both video styles run quality checks and a visual review before a Reel counts as done. "What's next" tells you the next step for the video you are working on, through [`next`](.claude/skills/next/SKILL.md). Every script and caption also goes through [`humanizer`](.claude/skills/humanizer/SKILL.md), a third party's skill that strips the tells of AI writing. Without a Zernio key, every Reel still ends with the MP4 and one file with each platform's caption, ready to post by hand.

### UI story

UI story is for talking-head Reels. You film yourself talking, and the edit puts the real thing you talk about on screen as you say it: footage of a product in use, its interface, a chart or a post. It cuts between three layouts:

![The three UI story layouts. Split puts real footage and graphics on a grid above you, with your head breaking out of a rounded frame at the bottom. Canvas is the grid alone, for a diagram or a list. Face is you full screen, with punch-ins.](docs/media/ui-story-layouts.svg)

A new visual lands about every two seconds, the captions light up word by word in your fonts, and motion graphics come in your accent colour. The Reel closes on your call to action and plays at 1.15x speed. The kit ships no music, so a bed plays under the Reel only once you add tracks you have the right to use.

Three of my own Reels in this style, made with the setup the kit grew out of. Each loop opens the whole Reel on YouTube.

<table>
<tr>
<td><a href="https://www.youtube.com/watch?v=I2mmYlfbocs"><img src="docs/media/ui-story-example-1.gif" width="240" alt="A UI story open: little attack bots swarm an app as a motion graphic, a proof card says one stolen API key, then the product card with its GitHub stars, above the speaker in a rounded frame."></a></td>
<td><a href="https://www.youtube.com/watch?v=is3rnAOH2gc"><img src="docs/media/ui-story-example-2.gif" width="240" alt="A UI story open: two developers' cards with GitHub star counters climbing, then a list of skills filling in, above the speaker."></a></td>
<td><a href="https://www.youtube.com/watch?v=o0Tz761yW34"><img src="docs/media/ui-story-example-3.gif" width="240" alt="A UI story open about this kit: a chat window fans out into icons for each step, then this repository's card marked 100% free, above the speaker."></a></td>
</tr>
</table>

### Mini me

Mini me needs no filming. A pixel character of you, drawn from 3 to 5 photos or from a description, does the talking. You approve the character sheet and then each pose. In the video it stands big and cropped at the waist, takes a new pose on every page, and each spoken phrase lands as a giant keyword headline in your colours. The voice-over is your own phone recording, which is free, or an ElevenLabs voice with your key.

[![Three moments from a mini me Reel: the opening headline, the character holding up a card with words on it, and the close, where the keyword is typed into a comment box.](docs/media/mini-me-example.gif)](docs/media/mini-me-example.mp4)

A test Reel the kit made for a made-up creator. The loop links to the whole Reel, with its sound.

## Not included

Version 1 leaves out:

- comment-to-DM rules
- email capture and resource pages
- an analytics dashboard and a weekly performance review
- other edit styles and script methods, clips, plain motion graphics, carousels and thumbnails
- a standalone script skill (script writing lives inside the two video styles)
- Slack as a research input
- Cowork, which cannot run the video renders
- Windows, Linux and Intel Macs: setup stops on them

## What you need

- A Mac with Apple silicon (M1 or newer). The kit is built and tested on these Macs, and setup stops on any other computer.
- At least 20 GB of free disk space. Setup downloads a few gigabytes of tools, and renders need room while they run. The machine check warns below 20 GB and stops below 5 GB.
- Claude Code on a Claude Max plan for the two video styles, because a UI story edit or a mini me build is one long agent run. Codex works too. It was tested on ChatGPT Pro at US$100 a month (October 2026).
- An internet connection during setup.
- Optional keys for Apify, an image model, ElevenLabs and Zernio. Each tool has a free way round it, and [Costs](#costs) has the sign-up links and rough prices.

Setup takes care of the rest and asks before each install: Homebrew, ffmpeg, uv with Python 3.11, Node 22 or newer, HyperFrames with `npm ci`, Chromium, GSAP, and the Python tools, which include speech to text and yt-dlp. The matting model downloads the first time a video needs it. Run `python3 bin/doctor.py` at any time to see where your Mac stands. It changes nothing.

### How the install is tested

Before each release:

- A smoke job, `.github/workflows/smoke.yml`, installs the kit on a fresh GitHub macOS runner with an Apple silicon chip and renders a three second card. On the runner it installs:
  - ffmpeg, with Homebrew
  - Python 3.11 and the Python tools, yt-dlp among them, with uv
  - HyperFrames, with `npm ci`
  - Chromium and GSAP

  Then it runs the machine check and the tests.
- The whole kit runs end to end as a made-up creator, in Claude Code and in Codex: onboarding, research, both video styles and a posting dry run.

No run on a clean Mac has tested three standard Homebrew steps that setup relies on: installing Homebrew itself, `brew install uv` and `brew install node`.

## Quick start

Install Claude Code or Codex first, and sign in. For Claude Code, run `curl -fsSL https://claude.ai/install.sh | bash` in Terminal, as its [setup page](https://code.claude.com/docs/en/setup) shows, then open a new Terminal window, run `claude` and log in through the browser prompts. For Codex, run `curl -fsSL https://chatgpt.com/codex/install.sh | sh`, as its [CLI page](https://learn.chatgpt.com/docs/codex/cli) shows, then open a new Terminal window, run `codex` and choose Sign in with ChatGPT. Whatever you say to the kit, "set me up" included, you type into that agent, not into Terminal.

### The fast way

Paste this into Claude Code or Codex, in any folder. It downloads the kit and starts the quick setup:

```text
Clone https://github.com/Richardeve1997/content-intelligence-kit into my home folder and work in that folder from now on. Read its CLAUDE.md, then read .claude/skills/onboard/SKILL.md and give me the quick setup.
```

Quick setup drafts your answers from one link, such as your website or a profile, and you correct the draft. It takes about 10 minutes of your time, plus the downloads. When it is done, open the `content-intelligence-kit` folder in your agent for everything after that.

### Step by step

```bash
git clone https://github.com/Richardeve1997/content-intelligence-kit
cd content-intelligence-kit
```

On a new Mac, `git clone` first asks to install Apple's command line developer tools. Say yes, and run both commands again once they are installed.

Open the folder in Claude Code or Codex by running `claude` or `codex` inside it, then say "set me up". You choose between the quick setup and the full one, a conversation of 30 to 45 minutes that asks about one thing at a time. Both save after every step, so you can stop and pick it up later. [ONBOARDING.md](ONBOARDING.md) walks through each step.

### Clone it, don't fork it

GitHub keeps a fork of a public repository public, and you cannot make it private. Your copy will hold your voice samples, photos and scripts. They sit in folders git ignores, but anything you ever commit to a fork is public for anyone to read. So clone the kit as above, or press "Use this template" on GitHub and make the new repository private.

## Costs

Apart from your Claude or ChatGPT plan, every paid tool is optional, and each has a free way round it. Keys go in `.env`, which git ignores. During setup your agent opens each sign-up page you want and tells you where the key is. `python3 -m kit.links` lists the same pages. The prices below come from each provider's pricing page. They change, so check them before you sign up.

The Apify, Zernio and Runpod links are referral links. If you sign up through one, I may earn a commission, and you pay nothing extra.

| Tool | What the kit uses it for | Rough cost (8 December 2026) | Without it |
| --- | --- | --- | --- |
| [Apify](https://www.apify.com?fpr=8tekah) (`APIFY_TOKEN`) | research on Instagram and TikTok creators | a free plan with US$5 of usage a month and no card, on which the official Instagram scraper costs about US$2.70 per 1,000 results. The kit caps each research run at US$0.25 for Instagram and US$0.50 for TikTok, and you can raise the caps. | YouTube creators through yt-dlp, and links you paste |
| An image model: [OpenAI](https://platform.openai.com/api-keys) (`OPENAI_API_KEY`), [Gemini](https://aistudio.google.com/apikey) (`GEMINI_API_KEY`) or a signed-in Codex CLI | drawing your mini me character and its poses | priced per image by OpenAI or Google, while a signed-in Codex CLI uses your ChatGPT plan. A character takes 9 images, plus one for each redraw. | the kit prints the prompts, you paste them into ChatGPT or Gemini, and you save the pictures into a folder |
| ElevenLabs, from [elevenlabs.io](https://elevenlabs.io) (`ELEVENLABS_API_KEY`) | a stock or cloned voice for mini me | instant voice cloning starts on the Starter plan: US$1 for the first month, then US$6 a month. ElevenLabs' free plan includes no commercial licence, so the videos you post need a paid plan. | record the voice-over on your phone |
| [Zernio](https://zernio.link/richard-eve) (`ZERNIO_API_KEY`) | scheduling posts on six platforms, and your own results as a research input | priced per connected account: the first 2 are free with no card, then US$6 a month each for accounts 3 to 10, so all six platforms come to about US$24 a month. Posts to X are paid for separately, from a prepaid balance, and connecting X needs a card. | post the MP4 by hand, with the caption file the kit writes |
| [Runpod](https://runpod.io?ref=cj875oyg) (optional, no key) | renting a GPU by the hour when your own computer is too slow or too full for transcription, matting and renders. The kit does not set this up for you: you start a Pod, run the step there and copy the files back. | on 13 December 2026 an RTX 4090 cost about US$0.34 an hour on Community Cloud or US$0.89 on Secure Cloud. A Pod is billed while it runs, so delete it when you are done. | run every step on your own computer, which is what the kit does by default |

## Codex

Codex reads `AGENTS.md`, which points it to `CLAUDE.md`, and it finds the same skills through `.agents/skills`, a link to `.claude/skills`. The kit sets up no hooks for Codex, so Codex runs the start-of-session check itself, and each skill records your corrections in its own Feedback step. In Codex the video styles need a paid ChatGPT plan, as they need Claude Max in Claude Code.

Codex usually runs commands in a sandbox that can write only in this folder and the temporary folder, and cannot reach the internet. Rendering video, installing tools, research, voice-overs and posting cannot run there, so for those steps Codex asks before it runs a command outside the sandbox. Say yes when it asks.

## Updating

Say "update the kit". It checks how your copy was made first:

- A clone of this repository updates with `git pull`. Your folders (`me/`, `work/` and `research/`) and `.env` are gitignored, so a pull leaves them alone.
- A copy made with "Use this template", a clone pointed at your own repository, or an unzipped download updates from the latest release through `bin/update_kit.py`. It shows what would change before it changes anything. A kit file you edited stays as you left it unless the release changed it too, and then your version is copied to `me/kit-backups/` before it is replaced.

When a release changes the dependencies, the update says so and names the commands to run: `uv sync --group video --group research --inexact`, then `npm ci`.

### This repo takes no pull requests

Pull requests are turned off for this repository, because the kit has one maintainer and takes no changes from anyone else. Clone it and make it yours instead. Edit anything in your copy, and keep lasting preferences as rules (say "going forward"), which updates never undo.

## Credits

Built by Richard Eve ([@artofthepossible.ai](https://www.instagram.com/artofthepossible.ai/)).

The kit is released under the MIT licence, in `LICENSE`. The fonts, tools and models it uses come from other projects under their own licences, listed in [THIRD_PARTY.md](THIRD_PARTY.md).

## Work with me

The kit is free, and you can run all of it yourself. If you would rather have help, I do consulting. I can set it up with you, or customise the pipeline for your business.

Start at [theaotp.com](https://theaotp.com). My Instagram and LinkedIn are linked there, so send me a message on either one and tell me what your business does and what you want the pipeline to do.
