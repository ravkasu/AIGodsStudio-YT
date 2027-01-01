# AIGodsStudio website

Episode-by-episode site for the AIGodsStudio YouTube channel. Each episode has its Shorts and a Full video,
plus the story in English, Telugu and Hindi, with Google Translate links for 24 more languages.
Plain HTML/CSS/JS, no build step. Works on GitHub Pages.

## Pages
- `#episodes`: all episodes, grouped by series (Bhagavad Gita first)
- `#gita-1`: Gita episode 1, Shorts tab
- `#gita-1-full`: Gita episode 1, Full video tab

Telugu is the default language. The language menu at the top switches the whole site between Telugu, English and Hindi.

## Add or update an episode
Everything lives in `episodes.js`:
- `shorts`: one entry per Short. Set `youtubeId` (after youtube.com/shorts/) or `src` (a file in `media/`).
- `full`: the long video. Set `youtubeId` or `src`. Leave both empty to show "Coming soon".
- `story.en`, `story.te`, `story.hi`: the story as paragraphs.
- `mantras`: Sanskrit lines with their meaning.
- `AIGODS_LINKS.latest`: the ids of the episodes shown under "New videos" at the top of the home page.

## Run locally
Open `index.html`, or run `python3 -m http.server` in this folder.
