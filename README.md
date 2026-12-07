# Mini Book Ornament Kit

3D-printed mini books wrapped in printed sticker-paper covers. Stack six on a ribbon for a Christmas ornament, or hang one on its own.

<p align="center">
  <img src="photos/stacked-ornament.jpg" width="380" alt="Stack of six mini books with printed covers on a black ribbon, washer on top">
  <img src="photos/stacked-spines.jpg" width="380" alt="Spines of the six-book stack, ribbon loop on top and knot below">
</p>

<!-- PHOTO TODO: single hanging book with cover and ribbon -->

> **Just want to print?** Grab the files from [`models/stacked/`](models/stacked) or [`models/hanging/`](models/hanging) and follow the [printing guide](docs/printing-guide.md).
<!-- MakerWorld link goes here once the model is posted -->

## What's in here

| What | Where | What it's for |
|---|---|---|
| **Stacked books (STL)** | [`models/stacked/`](models/stacked) | Regular and thin books for the stack, plus the ribbon washer |
| **Hanging books (STL)** | [`models/hanging/`](models/hanging) | Regular and thin single hanging books |
| **Model source** | [`models/source/`](models/source) | Change sizes in OpenSCAD and export new STLs |
| **Printing guide** | [`docs/printing-guide.md`](docs/printing-guide.md) | Print settings, cutting, wrapping, assembling the stack |
| **Cover guide** | [`docs/cover-guide.md`](docs/cover-guide.md) | Three ways to make covers, sizes, tips |
| **Blank wrap sheets** | [`templates/blank-wraps-regular.pdf`](templates/blank-wraps-regular.pdf), [`thin`](templates/blank-wraps-thin.pdf) | Print and draw covers by hand |
| **Design guides** | [`templates/guide-*.png`](templates) | Overlay for designing covers in Canva, Figma, Photoshop |
| **Claude skills** | [`.claude/skills/`](.claude/skills) | Teach Claude the whole process |
| **Cover scripts** | [`cover-art/scripts/`](cover-art/scripts) | The Python tools Claude runs to turn scans into print-ready covers |

## How it works

1. **Print the books.** PLA, no supports.

   <img src="photos/blank-prints.jpg" width="500" alt="Bare printed books: two stack books with the ribbon slot, two hanging books with the pocket and bar, and two black washers">

   *Left: stack books with the ribbon slot. Right: hanging books with the ribbon pocket in the top edge. Front: ribbon washers.*

2. **Make covers.** Each book gets one wrap (back, spine, front) on sticker paper. Six wraps fit on a Letter page.
3. **Wrap and stack.** Cut, stick, thread onto a ribbon with a washer at each end.

You can make covers three ways:

- **Draw by hand** on the blank sheets.
- **Design your own** in any app using the guide images.
- **Ask Claude** to turn a scan or photo of a real book cover into a print-ready wrap.

The third way is where the Claude skills come in.

## Using it with Claude

Real dust jacket scans are messy: they're tilted, the proportions don't match a mini book, the spine text is too wide, and back-cover text runs right to the cut edge. This kit includes three **skills**: instruction files that teach Claude the whole process, so it gets covers right the first time.

| Skill | What it teaches Claude |
|---|---|
| `mini-book-ornament` | The book design, every cover-fixing rule, which script to use when, and the checks to run before printing |
| `openscad-p1s-model` | How to write and change 3D models in OpenSCAD |
| `bambu-print-checklist` | Print settings: orientation, supports, walls, infill, filament |

The two printing skills are written for a Bambu Lab P1S but apply to most printers.

### Option 1: Claude Code (recommended)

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
- No git? Click the green **Code** button at the top of this page, choose **Download ZIP**, unzip it, then `cd` into the folder.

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

### Option 2: Cowork or the Claude app

Cowork and the Claude desktop and web apps use skills you upload once to your account.

1. Turn on code execution: **Settings > Capabilities > Code execution and file creation**. Skills need it to run the scripts.
2. Download the three zips from [`cowork-skills/`](cowork-skills):
   - `mini-book-ornament.zip`
   - `openscad-p1s-model.zip`
   - `bambu-print-checklist.zip`
3. Go to **Customize > Skills**, click **+**, choose **Create skill > Upload a skill**, and upload each zip.
4. Download this repo (green **Code** button > **Download ZIP**) and unzip it.
5. In Cowork, give Claude access to the unzipped folder. In a regular chat, upload the scripts and your scan instead.
6. Ask for a cover as in Option 1. Claude installs the Python packages it needs the first time.

Claude Code is smoother for this project because it runs everything on your own computer and can open the preview images directly. Cowork works too.

## Folder map

```
mini-book-ornament-kit/
├── README.md            you are here
├── CLAUDE.md            project notes Claude Code reads first
├── setup.sh             one-time Python setup for the cover scripts
├── requirements.txt     Python packages the scripts need
├── models/
│   ├── stacked/         stack books + ribbon washer
│   ├── hanging/         single hanging books
│   └── source/          OpenSCAD source + export script
├── templates/           blank wrap sheets + design guide PNGs
├── docs/                printing guide, cover guide
├── photos/              photos of finished ornaments
├── cover-art/
│   ├── cover-art-base/  put your scans and photos here
│   ├── panels/          finished front/spine/back PNGs (example_* is a sample)
│   └── scripts/         the cover tools
├── .claude/skills/      skills for Claude Code
└── cowork-skills/       the same skills zipped for Cowork / Claude app
```

Your covers, scans and print sheets stay on your computer. `.gitignore` keeps them out of git, since most book cover art is copyrighted.

## License

- **3D models** (`models/`): [CC BY-NC 4.0](models/LICENSE.md). Print them free for yourself and as gifts, with credit. **Selling prints needs a commercial license**: open an [issue](../../issues) or message me on MakerWorld.
- **Scripts, skills, templates and docs**: [MIT](LICENSE). Use and change them freely.

Made by Nate Greenwall.
