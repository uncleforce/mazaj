Output docs/images/demo.gif

Set Shell bash
Set FontSize 20
Set Width 1000
Set Height 420
Set Padding 24
Set TypingSpeed 70ms

Hide
Type "export VIRTUAL_ENV_DISABLE_PROMPT=1 && source .venv/bin/activate && export PS1='$ ' && export HOME=$(mktemp -d)"
Enter
Type `python -c "from datetime import datetime as d, timedelta as t; from mazaj.history import record_cup as r; [r(tea, 300, d.now().astimezone() - t(days=n)) for tea, days in {'karak': [0, 1, 2, 3, 5, 8, 9, 11], 'black': [0, 1, 4, 10], 'mint': [6, 12]}.items() for n in days]" && clear`
Enter
Sleep 1s
Show

Type "mazaj add mint 3 90"
Sleep 400ms
Enter
Sleep 1.5s

Type "mazaj list"
Sleep 400ms
Enter
Sleep 3s

Type "clear"
Enter
Sleep 300ms

Type "mazaj start green -m 0.1"
Sleep 400ms
Enter
Sleep 10s

Type "clear"
Enter
Sleep 300ms

Type "mazaj stats"
Sleep 400ms
Enter
Sleep 4s
