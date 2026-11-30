import re
import subprocess
import sys

from rsrc import envelope as env


def add_profile_option(parser):
    parser.add_argument("--profile", help="Chrome profile directory (overrides RSRC_CHROME_PROFILE; default: Default)")


def open_window(channel, args, environ, url):
    from rsrc.channels.x.connection import executable

    profile = args.profile if args.profile is not None else (environ.get("RSRC_CHROME_PROFILE") or "Default")
    if not re.fullmatch(r"Default|Profile [0-9]+", profile):
        return env.usage(channel, "open", "Use Default or a Chrome profile directory such as 'Profile 1'.")
    if sys.platform != "darwin" or not (binary := executable()):
        return env.envelope(channel, "open", {}, "chrome-window", error=env.error("config", "Google Chrome on macOS is required."))
    try:
        subprocess.Popen([binary, "--profile-directory=" + profile, "--new-window", url],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        return env.envelope(channel, "open", {}, "chrome-window", error=env.error("config", "Could not launch Google Chrome."))
    return env.envelope(channel, "open", {"profile": profile}, "chrome-window",
                        meta={"notes": ["Requested a normal Chrome window. No page content was read."]})
