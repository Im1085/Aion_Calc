# A2 Stat Grabber (Windows)

Reads your AION 2 stat screens while you click through them, then you press **Ctrl+V** on the calculator.

1. Install Python from python.org once, and tick "Add python.exe to PATH".
2. Double-click **A2 Stat Grabber.bat**. The first run installs `mss numpy pyperclip rapidocr_onnxruntime`, which takes about a minute.
3. In game, open your character's stats and click every tab or page: main, detailed, PvP/PvE and special. Pause about a second on each.
4. On the calculator, press **Ctrl+V** anywhere (not inside a text box). Check the list, then apply it to Now or Try.

- Everything runs on your PC with an offline OCR model. Nothing is saved or sent anywhere, and it never touches game memory or network traffic.
- It only reads the screen while a window titled "AION" is in front. Use `--title` if your window name differs, or `--any` to read any window.
- Use borderless or windowed mode. Exclusive fullscreen can capture as a black image.
- An AionFlex `af1.` build code can also be pasted with Ctrl+V. That fills skills, specialties, stigmas and passives.
