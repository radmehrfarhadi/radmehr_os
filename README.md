<p align="center">
  <img src="radmehr_os_logo.ico" width="100" alt="Radmehr OS Logo">
</p>

<h1 align="center">🚀 Radmehr OS</h1>

<p align="center">
  <b>A modular command-line operating system simulator built with Python</b>
</p>

<p align="center">
  Build • Learn • Explore • Automate
</p>

<p align="center">
  <b>v1.2.1 — The RUS Hotfix</b>
</p>

---

## 📖 About

**Radmehr OS** is a modular command-line operating system simulator built with Python.

The project started as a way to learn Python by building a real-world application **one module at a time**.

Radmehr OS combines multiple modules including **Artificial Intelligence, NASA Space tools, Games, Utilities, Settings, and automated GitHub backup**.

🚧 The project is actively under development, with new features being added continuously.

---

## Terminal demo

![Radmehr OS terminal demonstration](docs/terminal-demo.svg)

*Reconstructed from actual terminal output, with the username anonymized.*

## Try Radmehr OS

**New here? Read the [User Guide](docs/USER_GUIDE.md) to get started.**

[Source code](#-installation) · [Releases](https://github.com/radmehrfarhadi/radmehr_os/releases) · [Report a bug](https://github.com/radmehrfarhadi/radmehr_os/issues/new?template=bug_report.yml) · [Suggest a feature](https://github.com/radmehrfarhadi/radmehr_os/issues/new?template=feature_request.yml)

Start with the calculator or terminal games; no API key is needed for those features. Gemini AI requires your own API key. The updated Space module on main uses public APOD and ISS endpoints without API keys.

## Upcoming Space Hotfix (development branch)

* Migrated APOD to the public NASA Science WordPress API; enter dates as `YYMMDD` (for example, `160617`).
* Cleaned HTML explanations using BeautifulSoup.
* Migrated ISS tracking to the HTTPS Where The ISS At API.
* Removed NASA API key setup and renumbered Settings.
* Source customer tests, including the updated APOD and ISS features, were reported successful by the developer. New packaged builds still require testing.

## What's new in v1.2.1

The Radmehr Update System (RUS) checks GitHub releases, verifies SHA-256 digests, and supports backup and rollback for Python source installations. Version 1.2.1 addresses a Windows terminal restart issue.

Windows EXE and experimental MSIX builds are available through [GitHub Actions](https://github.com/radmehrfarhadi/radmehr_os/actions). MSIX packaging and user-data smoke tests have passed, but installed-package testing and trusted public signing are still pending. Do not bypass security warnings to install experimental packages.

## 🆕 What's New in v1.1

Released December 13, 2026.

* Radmehr Recovery System (RRS) with email verification and password reset.
* PBKDF2-HMAC-SHA256 password hashing with random salts and 600,000 iterations.
* Temporary-file replacement for password hash updates.
* Improved GitHub backup staging and error reporting.
* Local password hash removed from the current tracked files.

---

## ✨ Features

### 🤖 AI Module

* Gemini AI integration
* Interactive AI chat
* API key management

---

### 🌌 Space Module

* NASA Astronomy Picture of the Day (APOD)
* Open NASA images in the browser
* Display image titles
* Display NASA explanations
* ISS Live Tracker

---

### 🛠️ Tools Module

* Calculator
* Utility tools
* Expandable tool system
* Designed for adding new utilities over time

---

### 🎮 Games Module

* Terminal-based games
* Expandable game system
* Designed for adding new games

---

### ⚙️ Settings Module

* Change username
* Update Gemini API key
* Run GitHub backup
* View backup information
* Manage Radmehr OS settings
* Enter password-protected Developer Mode
* Recover a forgotten developer password

---

## 🔐 Radmehr Recovery System (RRS)

RRS provides a developer password recovery workflow through the Settings menu.

* Local security question and recovery email checks
* Authenticated WordPress REST API requests over HTTPS
* Six-digit email verification codes with a five-minute validity period and limited attempts
* New password confirmation and salted PBKDF2 hashing
* Temporary-file replacement to reduce the risk of incomplete password hash writes

Recovery requires privately provisioned local files and authorized server credentials. These are not distributed with the repository. The current implementation is a development prototype, not an independently audited authentication system; public distribution and additional security testing remain planned.

---

## 💾 GitHub Backup Module

Radmehr OS includes a built-in GitHub backup system for managing project backups.

It can:

* 🔍 Detect project changes automatically
* ➕ Stage new, modified, and deleted files across the repository
* 🛠️ Capture Git command errors for troubleshooting
* 📝 Create Git commits
* 🔄 Synchronize with GitHub using rebase
* 🚀 Push changes to the remote repository
* ⏭️ Skip the backup process when there are no changes

This module also makes Git and GitHub part of the programming experience.

---

## 📂 Project Structure

```text
radmehr_os/
│
├── radmehr_os.py
├── ai.py
├── space.py
├── games.py
├── tools.py
├── settings.py
├── github_backup.py
├── mode.py
├── recovery.py
├── requirements.txt
├── .gitignore
└── README.md
```

The project is organized into separate modules so that each part can be developed independently.

---

## 🔐 Private Files

The following files may contain private information and are intentionally excluded from Git:

```text
api_key_radmehr_os.txt
nasa_api_key.txt
name_radmehr_os.txt
password.hash
password.hash.tmp
recovery.hash
recovery_email.txt
.env
```

These files should remain on the local computer and **must never be committed to a public repository**.

> 🔒 Never publish API keys, passwords, application passwords, recovery codes, access tokens, or other secrets. Removing a tracked file does not erase its previous Git history.

---

## 🛠️ Technologies

* 🐍 Python
* 🤖 Google Gemini API
* 🌌 NASA Science APOD API and Where The ISS At API
* BeautifulSoup (HTML parsing)
* 🔀 Git
* 🐙 GitHub
* 📡 REST APIs
* WordPress REST API and PHP (recovery backend)
* PBKDF2-HMAC-SHA256
* 💻 Command-line interface

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/radmehrfarhadi/radmehr_os.git
```

### 2. Enter the project directory

```bash
cd radmehr_os
```

### 3. Install dependencies

```bash
pip install -r radmehr_os/requirements.txt
```

### 4. Run Radmehr OS

```bash
python radmehr_os/radmehr_os.py
```

---

## 📦 Requirements

Project dependencies are managed through:

```bash
pip install -r radmehr_os/requirements.txt
```

Current dependencies include:

* `requests`
* `google-genai`
* `psutil`
* `beautifulsoup4`

> Python standard-library modules do not need to be added to `requirements.txt`.

---

## 🗺️ Roadmap

### ✅ Completed

* [x] Gemini AI
* [x] NASA APOD
* [x] Settings Module
* [x] GitHub Backup
* [x] Modular project structure
* [x] ISS Live Tracker
* [x] Calculator
* [x] Radmehr Recovery System (initial implementation)
* [x] Improved GitHub Backup
* [x] Radmehr Update System (source builds)
* [x] Experimental MSIX packaging

### ⏳ Planned

* [ ] Additional recovery security testing and distribution setup
* [ ] Retry unpublished commits in GitHub Backup
* [ ] Installed MSIX testing and trusted public signing
* [ ] Weather Module
* [ ] Voice Assistant
* [ ] File Manager
* [ ] GUI Version
* [ ] Android Version
* [ ] Plugin System

---

## 🔏 Code signing policy

Trusted public code signing is not yet available. An application to SignPath Foundation is pending reconsideration. Experimental MSIX builds use temporary self-signed test certificates, not SignPath or Microsoft Store certificates.

### Team roles

* **Committer and reviewer:** [Radmehr Farhadi](https://github.com/radmehrfarhadi)
* **Approver:** [Radmehr Farhadi](https://github.com/radmehrfarhadi)

### Privacy

Radmehr OS may connect to third-party network services only when the user explicitly uses features that require them, including Google Gemini, NASA APIs, Where The ISS At, GitHub backup/synchronization, and the RRS recovery service. The project does not intentionally transfer information to other networked systems unless specifically requested by the user or required for a user-invoked feature.

When recovery is explicitly invoked, RRS communicates with the project's recovery backend to request and verify an email code. Local security-question answers and new developer passwords are checked or processed locally.

Users of network-dependent features are also subject to the privacy policies and terms of the corresponding third-party services.

---

## 🤝 Contributing

Suggestions, bug reports, and pull requests are welcome. If you try Radmehr OS, tell us which module you used, what worked, and what could be improved. For bug reports, include the version, operating system, and steps to reproduce the issue. Please remove personal information and API keys from logs.

You can:

* ⭐ Star the project
* 🐛 Report bugs
* 💡 Suggest new features
* 🍴 Fork the repository
* 🔧 Submit improvements

---

## 👨‍💻 Author

**Radmehr Farhadi**

🐙 GitHub: [@radmehrfarhadi](https://github.com/radmehrfarhadi)


---

⭐ If you like this project, consider giving it a Star.

**Made with ❤️ using Python.**

> **Learn → Build → Debug → Improve 🚀**
