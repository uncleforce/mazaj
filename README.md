# mazaj

[العربية](README.ar.md) | English

A tiny tea timer for your terminal.

![mazaj demo](docs/images/demo.gif)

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

Clone the repository, create a virtual environment, and install mazaj:

```bash
git clone https://github.com/uncleforce/mazaj.git
cd mazaj
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

The `mazaj` command works while the virtual environment is active. If you open a
new terminal, activate it again first.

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

For more options, check the help commands:

```bash
mazaj --help
mazaj start --help
```

## Teas

mazaj comes with four teas ready to use:

| Tea | Minutes | Water (°C) |
|---|---:|---:|
| black | 4 | 100 |
| green | 3 | 80 |
| white | 4 | 85 |
| karak | 5 | 100 |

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

- [ ] Add custom teas with `mazaj add`
- [ ] Show brewing statistics with `mazaj stats`
- [ ] Support different tea strength levels
- [ ] Support Arabic and English
- [ ] Publish mazaj on PyPI

## License

mazaj is licensed under the [MIT License](LICENSE).
