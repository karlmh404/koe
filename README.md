# Koe

Speak. Organize. Remember.

Koe is a shortcut-first voice organizer for Linux. It records only when you activate it, interprets a transcript, stores tasks in SQLite and sends desktop notifications. No Electron, background LLM, or account is required for basic text parsing.

## Install on Arch Linux

This is a local development PKGBUILD, not an uploaded AUR package. Run from the checkout as a normal user:

```sh
makepkg -si
koe init
systemctl --user enable --now koe-reminders.timer
koe doctor
```

A running PipeWire session and desktop notification daemon are required for microphone and notification functionality. For the optional selector, install `rofi` or `wofi`. Without either one, `koe show` displays a notification with open items.

## Set up voice

Default: `speech_backend: local`, `intent_backend: local`. The local intent backend is a basic English/French rules parser, not an LLM. It does not understand all free-form speech; it preserves the original transcript and flags some ambiguity. For richer interpretation use `local-llm` or `cloud`.

### Local transcription

Install/build whisper.cpp using your usual package or upstream workflow. Obtain a multilingual model, e.g. `ggml-base.bin` (not `base.en`), and place it in `~/.local/share/koe/models/ggml-base.bin`. If your executable is named differently from `whisper-cli`, edit `whisper_command` in `~/.config/koe/config.json`. `koe doctor` reports availability. Model files are not bundled.

### Cloud or local LLM

Edit `~/.config/koe/config.json` (run `koe init` first). For cloud transcription choose `speech_backend: cloud`; for cloud extraction choose `intent_backend: cloud`, and specify a model available to your API account in `intent_model`. The two settings are independent. `api_base` is the OpenAI-compatible base URL, `speech_model` defaults to `whisper-1`. API calls may cost money and send audio or text to that configured provider. Keep secrets out of Git:

```sh
umask 077
read -rs -p 'API key: ' key; echo
printf '%s\n' "$key" > ~/.config/koe/api.key
unset key
chmod 600 ~/.config/koe/api.key
```

Alternatively set `KOE_API_KEY` in the environment. For local LLM extraction choose `intent_backend: local-llm`, set `local_intent_url` to your running OpenAI-compatible local server, and `local_intent_model` to an installed model. No local LLM is started automatically. `timezone` may be set explicitly, e.g. `Europe/Paris`.

## Hyprland

For standard Hyprland configuration syntax:

```ini
bind = SUPER, R, exec, koe toggle
bind = SUPER SHIFT, R, exec, koe show
bind = SUPER ALT, R, exec, koe cancel
```

For Lua-configured Hyprland, add corresponding bindings using the existing config's binding API. Choose unused shortcuts and avoid replacing Caelestia shortcuts. Test `koe toggle` directly first. Press once to record, once to stop and save; cancel stops without saving. If transcription or extraction fails, Koe keeps the recording in its private state directory and prints the path; `koe retry /path/to/capture.wav` retries it. Delete the retained file manually when no longer needed. There is no continuous microphone listening. This initial version has no automatic recording timeout.

## Commands

```sh
koe add 'Rapport APAC rendu 11 janvier 2027 minuit'
koe list
koe show
koe done 1
koe list --all
koe toggle
koe cancel
koe doctor
```

The reminder timer checks every minute when your systemd user session is active. Missed reminders are checked after resuming/next timer activation. This version sends one notification per item; it does not yet support multiple alerts per item, a visual month calendar, synchronization, editing existing tasks by voice, or automatic links to Moodle. Midnight is ambiguous: the rules parser interprets it tentatively as 23:59 on the stated day and flags this in the record. Check dates before relying on them.

## Development

```sh
python3 -m unittest discover -s tests -v
python3 koe.py --version
```

Python 3 standard library only. SQLite stores entries in `$XDG_DATA_HOME/koe` (default `~/.local/share/koe`). Configuration and state follow XDG paths. Successful capture audio is removed; original text remains in the SQLite database. This MVP deliberately uses Python to make the workflow testable before committing to a Rust port. Desktop audio and Arch packaging should be verified on actual hardware.


## On-demand Ollama integration

Set intent_backend to "ollama" and local_intent_model to
"qwen2.5:1.5b" in the configuration file.

Koe starts a temporary local Ollama server when necessary
and shuts it down after processing. Date calculations are
performed deterministically rather than by the model.


## Native calendar

Run `koe show` to open the GTK4 organizer.

Browse the calendar, pending tasks, notes and completed
items. Select a day to see its tasks and reminders.

GTK4 and Python GObject bindings are optional.
