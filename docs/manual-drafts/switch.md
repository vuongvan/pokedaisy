---
title: Nintendo Switch (homebrew)
summary: "Install PokeDaisy on a Nintendo Switch that runs homebrew, where its games and saves go, and what it plays."
section: install
order: 30
keywords: [switch, nintendo switch, homebrew, nro, homebrew menu, hbmenu, joy-con, pro controller]
---

> DRAFT, not published. The Switch build isn't released yet (docs/plans/switch-port.md). When it ships: move this
> file into `docs/manual/`, set `order` among the install pages, add the two lines the plan names to `legal.md`, and
> add the download to the site's DOWNLOAD cards and README's "Download and install".

PokeDaisy runs on a Nintendo Switch that can start homebrew programs, as a program you open from the Homebrew Menu.
It plays Game Boy, Game Boy Color and Game Boy Advance games with the companion beside them, like the
[Linux version](linux-install.md).

## Before you start

PokeDaisy doesn't explain how to set up a console to run homebrew, and doesn't link to anything that does. If your
console doesn't run homebrew already, this version isn't for you: the [Android app](install.md) and the
[Linux version](linux-install.md) play the same games.

Know the risks of a modified console before you use one. Nintendo can ban a modified console from its online services,
and Nintendo's user agreement says it can make a modified console stop working. Running homebrew is your own choice.

PokeDaisy for Switch comes with no games, no Switch firmware, no console keys and no patches. It never reads or changes
anything of the console's own, and it doesn't go online. It doesn't play Switch games.

## Install

1. Download `pokedaisy.nro` from [pokedaisy.com](https://pokedaisy.com).
2. Put the SD card in your computer and copy the file to the `switch/pokedaisy/` folder on it (make the folder if it
   isn't there).
3. Put your games in `switch/pokedaisy/DATA/roms/`: `.gb`, `.gbc` and `.gba` files, zipped or not. Only games you
   dumped from your own cartridges.
4. Put the card back, open the Homebrew Menu and start PokeDaisy.

## Saves and states

Your saves are in `switch/pokedaisy/DATA/saves/`, named after the game, and your save states in
`switch/pokedaisy/DATA/states/`. A save from another emulator works if you copy it there under the game's name with
`.sav` at the end. Before a game starts, its save is copied to `DATA/backups/` first, the newest 10 different copies
kept.

## Controls

The Joy-Con and the Pro Controller work as the game's buttons, with the companion and the menus on the same keys as the
Linux version (see [Linux: controls](linux-install.md)). Press `+` and `-` together for PokeDaisy's own menu. The
HOME button leaves to the console's menu as in every program.

## What it doesn't do yet

- DS games and the other systems the Android app plays.
- Game media and covers from the internet: it doesn't go online.
- The web companion on a phone.
