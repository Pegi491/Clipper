# Clipper

A web browser for macOS with a vertical tab sidebar, built on WebKit.

- Profiles with separate website data, and Spaces with their own pinned and regular tabs
- Command bar for open tabs, history and commands; Split View with up to four panes
- Password manager that saves, suggests and fills logins (stored encrypted on your Mac)
- Per-site camera, microphone and location permissions; incognito windows
- Windows, spaces and tabs come back as they were when you quit

No account is needed to download or use it.

## Download

Get the latest `.dmg` from [Releases](https://github.com/Pegi491/Clipper/releases/latest),
open it and drag Clipper to Applications. Requires macOS 15.4 or later (Apple silicon or Intel).
Builds are signed with Developer ID and notarized by Apple.

## YouTube rules

Clipper's YouTube ad blocker downloads [`shields/youtube.json`](shields/youtube.json) every six
hours. A scheduled workflow keeps it in step with
[uBlock Origin's YouTube filters](https://github.com/uBlockOrigin/uAssets/blob/master/filters/quick-fixes.txt),
so a change on YouTube's side doesn't need a new Clipper release.
