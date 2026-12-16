# Radmehr OS User Guide

Welcome! Radmehr OS is a Python command-line OS simulator, not a replacement for Windows or Linux.

This guide describes the current source on `main`; older releases may have different Settings numbers and NASA API key requirements.

## Getting started

Install Python 3 (the Windows build uses Python 3.13) and Git. In a terminal:

```bash
git clone https://github.com/radmehrfarhadi/radmehr_os.git
cd radmehr_os
python -m pip install -r radmehr_os/requirements.txt
python radmehr_os/radmehr_os.py
```

Enter a nickname when prompted. No developer password is needed for normal use.

Experimental downloads are listed on [Releases](https://github.com/radmehrfarhadi/radmehr_os/releases). Windows build artifacts are also available through [Actions](https://github.com/radmehrfarhadi/radmehr_os/actions). Extract the entire Windows build folder before running the EXE. Public trusted signing is pending; do not bypass operating system security warnings. The source installation is the recommended starting point.

## Main menu

| Option | Feature |
| --- | --- |
| 1 | Games |
| 2 | AI |
| 3 | Space |
| 4 | Tools |
| 5 | Settings |
| 0 | Exit |

## Try the calculator

Choose 4, then 1. Enter an expression with spaces, such as `10 + 5`. Supported operators are +, -, *, and /. Type `back` to return to Tools, then 2 to exit Tools.

## Play a game

Choose 1 from the main menu. Choose 1 for Number Guessing (1–100), or 2 for Rock Paper Scissors. Enter rock, paper, or scissors when prompted. Choose 3 in the Games menu to return.

## AI and Space

Gemini chat requires your own Gemini API key and internet access. In Settings, option 1 edits the Gemini key.

Choose 3 from the main menu to open Space. Choose 1 for NASA Astronomy Picture of the Day and enter a date in `YYMMDD` format (for example, `160617` for June 17, 2016). The program opens the image URL and displays the title and cleaned explanation. Choose 3 for ISS location to display coordinates and open Google Maps. Choose 2 to exit Space.

The updated APOD and ISS services do not require API keys, but both need internet access. External services may be unavailable or have usage limits. Games and the calculator do not need API keys.

## Settings and updates

Choose 5 from the main menu. Option 2 changes your nickname; option 5 checks for updates. Option 6 exits the normal Settings menu. Options 3 and 4 are reserved for developer access and recovery.

RUS automatic installation is experimental and intended for Python source installations. Packaged EXE builds can check for updates but do not automatically install source updates. Back up important local data before updating. Developer Mode, developer recovery, and GitHub backup are private development features, not required for normal users.

## Privacy and troubleshooting

API keys and other local settings may be stored in local text files. Never publish them or include them in screenshots or bug reports. See the [privacy policy](../PRIVACY.md).

If imports fail, rerun the dependency installation command. If an online feature fails, check your connection and API key where applicable.

## Feedback

Found a bug or have an idea? [Report a bug](https://github.com/radmehrfarhadi/radmehr_os/issues/new?template=bug_report.yml) or [suggest a feature](https://github.com/radmehrfarhadi/radmehr_os/issues/new?template=feature_request.yml) with your version, operating system, steps to reproduce, and expected versus actual behavior. Remove personal information and secrets first.

Thanks for trying Radmehr OS!
