# Script for the README demo GIF. Rebuild it from the project root with:
#
#     vhs docs/demo.tape
#
# Docs: https://github.com/charmbracelet/vhs

Output docs/images/demo.gif

Set Shell bash
Set FontSize 20
Set Width 1000
Set Height 340
Set Padding 24
Set TypingSpeed 70ms

# Setup the viewer should not see: activate the venv and use a plain "$ "
# prompt, so no user name or folder path ends up in the GIF.
Hide
Type "export VIRTUAL_ENV_DISABLE_PROMPT=1 && source .venv/bin/activate && export PS1='$ ' && clear"
Enter
Sleep 1s
Show

Type "mazaj list"
Sleep 400ms
Enter
Sleep 3s

Type "clear"
Enter
Sleep 300ms

# -m 0.1 = 6 seconds, so the GIF stays short.
Type "mazaj start green -m 0.1"
Sleep 400ms
Enter
Sleep 10s
