# Using the kit with Claude

This kit includes three **skills**: instruction files that teach Claude how to turn messy cover scans into print-ready wraps, and how to model and print the books.

| Skill | What it teaches Claude |
|---|---|
| `mini-book-ornament` | The book design, every cover-fixing rule, which script to use when, and the checks to run before printing |
| `openscad-p1s-model` | How to write and change 3D models in OpenSCAD |
| `bambu-print-checklist` | Print settings: orientation, supports, walls, infill, filament |

The two printing skills are written for a Bambu Lab P1S but apply to most printers.

## Set up Claude Code

Claude Code is Anthropic's coding assistant that runs in your terminal or the Claude desktop app. It can run the scripts directly on your computer. [Install Claude Code](https://docs.claude.com/en/docs/claude-code/overview) if you don't have it.

**Step 1: Download this repo.** In the terminal (the Mac app is called Terminal):

```bash
cd ~/Documents
git clone https://github.com/ngreenwall/mini-book-ornament-kit.git
cd mini-book-ornament-kit
```

What it does and why:
- `git clone` downloads a copy of this whole project into a new folder in your Documents.
- `cd` moves you into that folder.
- No git? Click the green **Code** button on the [GitHub page](https://github.com/ngreenwall/mini-book-ornament-kit), choose **Download ZIP**, unzip it, then `cd` into the folder.

**Step 2: Set up the cover scripts.**

```bash
./setup.sh
```

What it does and why:
- The cover scripts are written in Python and need a few image-processing packages.
- This makes a private Python environment in a `.venv` folder inside the project, so nothing else on your computer changes.
- It installs the packages there, then builds a test sheet to prove it works. Expect a minute or two.
- If it says you need Python, install Python 3.12 (Mac: `brew install python@3.12`; or download it from [python.org](https://www.python.org/downloads/)) and run it again.

**Step 3: Start Claude in the folder.**

```bash
claude
```

What it does and why:
- Claude Code automatically loads the skills in `.claude/skills/` and the project notes in `CLAUDE.md` whenever you open it in this folder.
- There's nothing else to install.

**Step 4: Try it.**

```
Put the example book on a print sheet.
```

Then make a real one: save a scan in `cover-art/cover-art-base/` and ask, for example, *"Make a mini book cover from cover-art-base/gatsby.jpg, regular size."*
