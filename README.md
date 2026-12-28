# mazaj

[العربية](https://github.com/uncleforce/mazaj/blob/main/README.ar.md) | English

A tiny tea timer for your terminal.

![mazaj demo](https://raw.githubusercontent.com/uncleforce/mazaj/main/docs/images/demo.gif)

## Why mazaj?

I needed a simple timer for my tea. Since I spend a lot of time in the terminal,
I wanted something I could use without switching to my phone or opening another
app just to check the time.

So I built mazaj: choose your tea, start the timer, and get a sound and a
notification when it's ready. It also tells you how hot the water should be.

The name "mazaj" (مزاج) means "mood" in Arabic. It's a good fit because tea and
mood go together. Sometimes, a good cup of tea is all you need to make your
break a little better.

## Installation

You'll need Python 3.10 or newer.

The easiest way to install mazaj is with [pipx](https://pipx.pypa.io), so the
command works in any terminal:

```bash
pipx install mazaj
```

You can also use pip inside a virtual environment:

```bash
pip install mazaj
```

To make sure everything works, run:

```bash
mazaj --help
```

## Usage

List the available teas:

```bash
mazaj list
```

Start a timer:

```bash
mazaj start black
```

You can also change the brewing time for a single run (or use `-m 2` for short):

```bash
mazaj start green --minutes 2
```

While the timer is running, mazaj shows a countdown with a progress bar. When it's
done, you'll hear a sound and get a notification.

A few things worth knowing:

- Tea names are case-insensitive, so `Karak` and `karak` work the same way.
- You can use decimal minutes, like `-m 2.5`.
- If you enter an unknown tea, mazaj shows you the available options.
- Press `Ctrl+C` to stop the timer.

You can also add and remove your own teas. See [Your own teas](#your-own-teas).

For more options, check the help commands:

```bash
mazaj --help
mazaj start --help
```

## Teas

mazaj comes with three teas ready to use:

| Tea | Minutes | Water (°C) |
|---|---:|---:|
| black | 4 | 100 |
| green | 3 | 80 |
| karak | 5 | 100 |

## Your own teas

You can add your own teas to mazaj and set the brewing time and water temperature.

```bash
mazaj add mint 3 90
mazaj add sage 4
```

The temperature is optional and defaults to 100°C.

Adding a tea with an existing name updates it. You can even replace a built-in tea
with your own settings. Want stronger karak? Give it more time:

```bash
mazaj add karak 7
```

To remove a tea:

```bash
mazaj remove mint
```

This removes your custom tea. If you replaced a built-in tea, removing your version
restores the original settings. Built-in teas cannot be deleted.

Tea names can use English letters, numbers, and hyphens. Names are automatically
converted to lowercase.

You can see where each tea comes from in `mazaj list`:

- `built-in`: Comes with mazaj
- `yours`: Added by you
- `yours (replaces built-in)`: Your version of a built-in tea

Your custom teas are saved locally:

| System  | Location                                        |
| ------- | ----------------------------------------------- |
| macOS   | `~/Library/Application Support/mazaj/teas.json` |
| Linux   | `~/.config/mazaj/teas.json`                     |
| Windows | `%APPDATA%\mazaj\teas.json`                     |

## Your tea stats

mazaj counts every cup you finish. To see your numbers, run:

```bash
mazaj stats
```

You'll see how many cups you made today, this week, and in total, along with your
favorite tea.

- A cup counts when the timer finishes, so stopping it with `Ctrl+C` doesn't count.
- Timers shorter than a minute don't count.
- Weeks start on Sunday.

Your history stays on your computer, in a file called `history.jsonl` in the same
folder as your custom teas. Delete the file to start from zero.

## Notifications on macOS

On macOS, notifications from mazaj appear under **Script Editor**.

If you don't see them, go to System Settings → Notifications → Script Editor and
enable notifications.

## Development

First, clone the repository and create a virtual environment:

```bash
git clone https://github.com/uncleforce/mazaj.git
cd mazaj
python3 -m venv .venv
source .venv/bin/activate
```

Install mazaj with its development dependencies:

```bash
pip install -e ".[dev]"
```

The `-e` option installs mazaj in editable mode, so changes to the source code are
available without reinstalling the package. The `[dev]` extra also installs the
development dependencies, including pytest.

Run the tests with:

```bash
pytest
```

To regenerate the demo screenshots and GIF (the GIF requires
[vhs](https://github.com/charmbracelet/vhs)):

```bash
python scripts/make_screenshots.py
vhs docs/demo.tape
```

## Roadmap

A few things I'd like to add to mazaj:

- [x] Add custom teas with `mazaj add`
- [x] Show brewing statistics with `mazaj stats`
- [ ] Support different tea strength levels
- [ ] Support Arabic and English
- [x] Publish mazaj on PyPI

## License

mazaj is licensed under the [MIT License](https://github.com/uncleforce/mazaj/blob/main/LICENSE).
