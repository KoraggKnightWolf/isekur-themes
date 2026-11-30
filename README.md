# iSekur themes

**Website: [gcanosa.github.io/isekur-site](https://gcanosa.github.io/isekur-site/)** · **Docs: [the manual](https://gcanosa.github.io/isekur-site/docs.html#themes)**

Community color themes for [iSekur](https://github.com/gcanosa/iSekur), the terminal IRC client with a
built-in webchat. A theme is one small text file that sets the colors of the terminal and the webchat.

- **iSekur** (source, releases): <https://github.com/gcanosa/iSekur>
- **Website**: <https://gcanosa.github.io/isekur-site/>
- **Plugins**: <https://github.com/gcanosa/isekur-plugins>

The 46 themes that come with iSekur are not here; they're installed with it. Try them with `/theme`. This
repo holds the themes people add after that, the rules for making your own, and the [screenshots](screenshots)
iSekur's webchat shows in `/theme`, for those 46 too.

![iSekur in the Neon theme](https://gcanosa.github.io/isekur-site/img/chat-neon.png)
![iSekur in the Dracula theme](https://gcanosa.github.io/isekur-site/img/chat-dracula.png)
![iSekur in the Rosé Pine theme](https://gcanosa.github.io/isekur-site/img/chat-rose-pine.png)
![iSekur in the mIRC theme](https://gcanosa.github.io/isekur-site/img/chat-mirc.png)

## Themes in this repo

[index.json](index.json) lists every theme here with its author, description, date and sha256. The table below is
generated from it.

<!-- themes:start -->
| Theme | Author | What it looks like | Install |
|---|---|---|---|
| **example-ocean** | Gerardo Canosa | A dark navy theme with cyan and mint accents; the model that docs/template.theme explains line by line | [.theme](themes/example-ocean.theme) |
<!-- themes:end -->

## Install a theme

### From iSekur

With iSekur from its git repository (newer than release 0.6), run `/theme` in the terminal or the webchat. The
themes here are listed under **Available**: move over one to preview it, and press Enter to install it and switch
to it. A **◆** marks a theme that didn't come with iSekur; Alt+U (or Delete) uninstalls it. A theme file you
already have under the same name is never overwritten: rename or remove yours first.

### By hand

1. Download the `.theme` file (the link in the table, or the raw file on GitHub) into your theme folder:

   ```sh
   mkdir -p ~/.config/isekur/themes
   curl -L -o ~/.config/isekur/themes/example-ocean.theme \
     https://raw.githubusercontent.com/gcanosa/isekur-themes/main/themes/example-ocean.theme
   ```

2. In iSekur, run `/theme example-ocean`. It shows at once; press Enter to keep it, or Esc to go back.
   The webchat uses the same theme.
3. Run `/save` to keep it after a restart.

`/theme` alone opens the picker: type to filter, and the arrow keys preview each theme live. Installed
themes appear there next to the built-in ones.

## The format

A theme is a plain text file named `<name>.theme`. Lines starting with `#` or `;` are comments. It has
three sections, and each line inside a section is `key = value`:

```ini
[colors]
default = #d8e6f2 #0d1b2a
error   = #ef476f #0d1b2a bold

[nicks]
palette = #4cc9f0 #7ae7c7 #ffb703 #f4a261

[layout]
nicklist       = on
nicklist_width = 18
```

### `[colors]`

Each value is `<text> [background] [attributes]`:

- **Colors**: `#rrggbb` (exact on a truecolor terminal), a number `0`-`255` (xterm palette), a name
  (`black red green yellow blue magenta cyan white grey orange pink purple brightwhite`) or `default`
  (the terminal's own color).
- **Attributes**: `bold italic underline reverse dim`, in any position after the colors.
- **`default` is required.** It is the text and background everything else falls back to. Its text must
  read on its background at 4.5:1 contrast or more (the WCAG standard for normal text).
- Any other key you leave out takes the `default` colors.

The keys are the elements iSekur draws. [docs/template.theme](docs/template.theme) lists every one with what
it colors.

### `[nicks]`

`palette` is up to 16 colors, separated by spaces. Each nick gets one by its name. With one color, nicks
are not colored. Leave the section out and iSekur uses a built-in palette.

### `[layout]`

| Key | Values |
|---|---|
| `nicklist` | `on` or `off` |
| `nicklist_width`, `tab_bar_width`, `nick_width` | whole numbers (columns) |
| `timestamp` | a time format such as `%H:%M` |
| `separator`, `nick_brackets`, `event_marker` | text |
| `font` | a font stack for the webchat |
| `window` | `mac` or `win95` (the webchat's dialog buttons) |
| `mirc_colors` | `on` or `off` (off shows mIRC color codes as plain text) |

### Valid and not valid

| Valid | Not valid (and why) |
|---|---|
| `error = #ef476f` | `error = #ef4` (must be six hex digits) |
| `error = red bold` | `error = red green blue` (at most two colors: text and background) |
| `error = default` | `error = ochre` (not a name iSekur knows; it would silently use the terminal's color) |
| `default = #d8e6f2 #0d1b2a` (readable) | `default = #333333 #444444` (too low contrast to read) |
| `[colors]` with `default` set | `[colors]` with no `default` line |
| `nicklist_width = 18` | `nicklist_width = wide` |
| `window = win95` | `window = osx` |
| `[colors] link = #7aa2f7 default` | `[cheese]` (unknown section) and `cheese = red` (not a key iSekur reads) |
| A file under 16 KB, named `example-ocean.theme` | A name iSekur ships (`dracula.theme`), or capitals and spaces |

Never put code, links or anything else in a theme. It is only colors and layout, and that is all it can do.

## Make a theme

1. Copy [docs/template.theme](docs/template.theme) to `themes/<your-name>.theme`. Keep only the keys you
   want to change, or change them all.
2. Install it locally (see above) and try it with `/theme <your-name>`. Look at the terminal and the
   webchat, in a busy channel, with the nick list on, and with a highlight, a join and a notice.
3. Run the checks:

   ```sh
   python3 check.py
   ```

   It reads your file the way iSekur does and prints each problem with its line number.

## Publish a theme (pull request)

1. Fork this repo and create a branch.
2. Add `themes/<your-name>.theme`. The name is lowercase letters, digits and dashes, 2 to 40 characters.
3. Add an entry to [index.json](index.json):

   ```json
   {
     "name": "your-name",
     "author": "Your Name",
     "github": "your-github-user",
     "contact": "you@example.org",
     "description": "One line about the look, 140 characters at most",
     "file": "themes/your-name.theme",
     "sha256": ""
   }
   ```

   iSekur's `/theme` picker shows these. `github` (the user name, no `@`) and `contact` (an email or an
   `https://` page, public once merged) are optional; leave out the ones you don't want shown.
4. Run `python3 check.py --fix`. It fills in the sha256 and the `added` date, and regenerates the table above.
5. Optional: add `screenshots/your-name.png`, a picture of iSekur in your theme (under 300 KB). The table
   shows it when it's there.
6. Run `python3 check.py` again. It must end with no errors. The same check runs on your pull request.
7. Open the pull request. Say what the theme is for (a dark terminal, low glare, high contrast...) if the
   description doesn't.

A maintainer checks that it reads well, that the name is free, and that the description is honest. The
checks run on every pull request, so a failing one can be fixed in the same branch.

By contributing, you agree your theme is released under GPL-3.0-or-later, like iSekur (see
[LICENSE](LICENSE)). You keep the copyright to your own work.

## Questions

Open an issue here for a theme or the format, or in the [iSekur repo](https://github.com/gcanosa/iSekur/issues)
for anything about the client itself.
