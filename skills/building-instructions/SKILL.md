---
name: building-instructions
description: Turns a folder of photos or a video (a file or a YouTube link) of a brick or robot build (LEGO Duplo, WeDo, SPIKE, any kit) into IT Experts building instructions - a cover with title, logo and pictures, then numbered pages with the parts and how they connect, white backgrounds, finished model last. Asks first whether to work from photos or a video, shows a preview, then makes a PDF. Use whenever the user wants building or assembly instructions, a step-by-step build guide or a "manual" from photos, a folder or a video, or wants to change one made earlier, even if they only name the folder, the link or the robot. Also in Greek - οδηγίες κατασκευής, οδηγίες συναρμολόγησης, "κάνε οδηγίες από τις φωτογραφίες", "κάνε οδηγίες από το βίντεο", "φτιάξε οδηγίες για το ρομπότ".
---

# Building instructions from photos or a video

The result: A4 landscape. A coloured cover (title left, IT Experts logo right, the finished robot large, two real-life photos of the thing it represents). Then one page per step: small number top left, small box with the parts, large picture of them connected, logo bottom left. The last page is the finished robot. Children follow these, so a page that shows the wrong parts is worse than a page that looks plain.

`S` below is this skill's `scripts` folder. Quote every path: folders here have spaces and Greek names. Speak the user's language; the page text is Greek.

## 1. Photos or video?

Ask this before anything else, with the question tool if you have one: **should the instructions come from the photos in a folder, or from a video?** The two need different work, so do not guess. Skip the question only when they already gave the folder, the video or the link, or said which one it is.

**If they choose photos**, ask "In which folder are the images?" and open a folder window for the answer, in the same turn, without waiting for a reply. Say in one line that a window is opening and that it lists only folders, not the photos in them. Then run:

`python "S/pick.py" folder "<current folder>"`

Give the command the longest time limit you can (10 minutes), because it waits for the user. It prints the chosen folder, how many photos are in it, and any subfolders with photos.

- `CANCELLED`, or the time ran out: ask for the path in the chat, and offer to open the window again.
- `NO WINDOW`: this computer cannot show one, so ask for the path in the chat.
- 0 photos but a subfolder has some: with one such subfolder use it and say so, with several ask which.

Skip the window only when they already named or attached the folder. Never pick a folder yourself, not even the one the chat is open in: a guess can turn the wrong robot into a whole booklet.

**If they choose a video**, ask whether it is a file or a link, and whether they filmed it themselves. For a file, open the same kind of window with `python "S/pick.py" video "<current folder>"`.

Then, for both:

- **Cover colour**. Suggest two or three that suit the robot once you can see it, plus the yellow used for the Μπουλντόζα (`#f7c51e`). If you can already see the photos or the video, look first and then ask only for the colour.

Which route:

| source | route |
|---|---|
| Folder of photos | Sections 2 to 8 |
| Video file they or a colleague filmed | "From their own video" below, then sections 2 to 8 with the saved frames as the photos |
| Their own video, but online | Ask for the original file: sharper, and the row above works. If they no longer have it, the row below |
| Somebody else's video, online or as a file | Read `references/drawing.md` and follow it. Watch the video to learn the build, and draw every step yourself. Do not download it or paste its pictures into the pages: they belong to whoever made it |

Run `python "S/check_setup.py"`. If something is missing, show the user the install command it prints and ask before running it. On a computer without the background model, mention that it downloads once (about 176 MB).

### From their own video

1. `python "S/video.py" steps "<video>" "<work folder>"` finds the moments when nothing moves and puts them on `moments*.jpg`, each with its time. Those are usually the parts laid out and the model after each connection.
2. Read the sheets. Where a step is missing, or a hand covers something, look closer: `python "S/video.py" look "<video>" "<work folder>" 40 55 0.5` shows every half second from 40 to 55 s.
3. `python "S/video.py" grab "<video>" "<work folder>" 12.5 18 24.2 ...` saves the sharpest frame near each time as `frames/t00012.5.jpg`. Choose frames without hands, with the whole model in view.
4. Carry on with section 2 (skip `sheet.py`; you have seen the frames). In the plan, `"folder"` is the `frames` folder.

People rarely film the parts on their own. If they are only seen inside a wider picture, `crop` them out of it. If they are never shown clearly, leave `parts` out, name the parts in `note`, and tell the user which photos would fill the gap. Video is less sharp than photos, so say so if it shows on the pages.

## 2. Look and pair

Work folder: `~/.claude/building-instructions/<title>/`. It keeps the plan, so a later "change page 4" is quick. Never write working files into the photo folder, and never change the photos.

`python "S/sheet.py" "<photo folder>" "<work folder>"` makes numbered contact sheets in the order the photos were taken. Read all of them, then decide what each photo is:

- **Parts**: loose pieces lying apart.
- **Connection**: the model so far. Usually taken right after its parts photo.
- **Finished**: the last, complete model. With two, use the best full view on the last page and the other on the cover.

Do not trust the order alone. For each step ask: what is new in this connection photo compared with the previous one, and are exactly those pieces in the parts photo? This finds photos taken late or without a time, a parts photo used by two steps, and several parts photos taken in a row before their connections. Open single photos at full size when a detail decides it. When the model needs more of a part than the photo shows (two wheels photographed, four fitted), set a count such as `×2`.

When a pair is uncertain or a photo seems missing, make the best guess, carry on, and keep a list for the user. They prefer to correct a preview over answering questions first.

Title: the folder name, in correct spelling. If the folder name has a typo, use the right word and mention it.

## 3. plan.json

Write it in the work folder:

```json
{
 "title": "Μπουλντόζα",
 "folder": "C:/.../Μπουλντόζα",
 "color": "#f7c51e",
 "cover": "IMG_9544.jpeg",
 "real": [{"file": "real1.jpg", "centre": [0.5, 0.55]}, {"file": "real2.jpg"}],
 "steps": [
  {"parts": "IMG_9508.jpeg", "build": "IMG_9509.jpeg"},
  {"parts": {"photo": "IMG_9512.jpeg", "count": "×2"}, "build": "IMG_9514.jpeg"},
  {"parts": ["IMG_1.jpeg", "IMG_2.jpeg"], "build": "IMG_3.jpeg", "turn": true, "note": "Σύνδεσε το καλώδιο στο Smarthub"}
 ],
 "final": "IMG_9545.jpeg"
}
```

`parts` may be one photo, up to four, or left out. `turn` adds a "turn it round" icon, `flip` an "upside down" one. `note` is one short line, only when pictures cannot say it. `centre` moves the crop of a real photo. Anywhere a photo is named, an object can replace it:

| key | use |
|---|---|
| `crop` | `[left, top, right, bottom]` as 0-1 of the photo, tight around what to show. For a parts photo that also has pieces of another step, or when the automatic crop is wrong |
| `mode` | `colour` (sharp; coloured and black parts only), `ai` (any part or background, softer edges), default `auto` |
| `outline` | list of polygons to keep, `[[[x,y],...]]` as 0-1 of the cropped picture |
| `erase` | the same, to remove |

## 4. Real photos for the cover

`python "S/real_photos.py" search "bulldozer" "<work folder>"`, with an English word for the real thing the robot represents. Read `real_choices.jpg` and pick two that show it clearly, whole, and from different views. Prefer CC0 and public domain, which need no credit. Then `python "S/real_photos.py" use "<work folder>" 7 12` downloads them and prints the `real` entry for the plan. Keep the `credit` it adds to other licences: the licence requires it. Their backgrounds stay.

If nothing suits (an invented creature, for example), leave `real` out and the robot fills the cover. Say so.

## 5. White backgrounds

`python "S/cut.py" "<work folder>/plan.json"` crops every picture and whitens its background: about a minute for 40 photos. Names are `p7` (parts, step 7; `p7a`, `p7b` with several), `c7` (connection), `final`, `cover`. Add `c7,p7` at the end to redo only those.

Read every `check*.jpg` (before above, after below) and look for: a missing part, especially thin axles and clear, white or grey pieces; holes in the model; leftovers of the table. A lost part misleads the builder, so fix it. Rough edges only matter if they show at page size. Zoom in on pictures the script tells you to look at.

- Table visible inside a tyre or ring: `"mode": "colour"`.
- White, grey or clear part missing: `"mode": "ai"`, and if that fails an `outline`.
- Leftover shadow or object: `erase`, or a tighter `crop`.
- For polygons, `python "S/cut.py" plan.json --grid c7` draws a 0-1 grid on the picture to read coordinates from.

"Model is cut off" means the photo itself lacks that part. On the right side the page hides it by running the picture to the edge. Any other side stays visible. Either way tell the user which photo to retake.

## 6. Preview, then stop

`python "S/build.py" "<work folder>/plan.json"` writes `<title> - preview.html` into `exports` in the work folder and draws all pages in `overview1.png` (20 per picture). Read the overview and compare each step with the plan once more: right parts, right connection, numbers in order, nothing over the logo.

Show the preview: send the file if you have a tool for that, otherwise open it in their browser. Do not save it anywhere else yet; section 8 asks where. Then tell them briefly:
- the number of steps,
- the pages to check and why (guessed pairs, missing photos, counts you added),
- photos worth retaking, or moments worth filming again,
- where the real photos came from.

End by asking whether they want it as a PDF or want something changed first. Do not make the PDF before they answer: approving the preview is how they catch wrong pairs.

For changes, edit the plan and run `build.py`. If pictures no longer match the plan (a new crop, or a step added or moved), it stops and prints the exact `cut.py` command to run first. Then look at the new `check*.jpg`.

## 7. PDF

After their yes: `python "S/build.py" "<work folder>/plan.json" --pdf`. It writes `<title> - Οδηγίες.pdf` into `exports` too and checks page count, size and pictures.

Look at the real PDF once. On Windows:
`powershell -NoProfile -ExecutionPolicy Bypass -File "S/pdf_overview.ps1" "<file>.pdf" "<work folder>/pdf.png"`
It may report a crash while closing; if it printed the page count and the picture exists, it worked. Elsewhere, read the PDF directly.

## 8. Ask where to save

When the PDF is ready, or when they are happy with the preview and want no PDF, always ask where to save the files. Say in one line that a window is opening for it, and in the same turn run, again with the longest time limit:

`python "S/save.py" "<work folder>/plan.json" "<folder of the photos or the video>"`

The window starts in that folder, and they can choose or make another. It copies the PDF and the preview there.

- `EXISTS`: files with these names are already in that folder and nothing was copied. Ask whether to replace them. Yes: run it again with `--to "<folder>" --replace`. No: open the window again.
- `CANCELLED`, `NO WINDOW`, or the time ran out: ask for the folder in the chat and use `--to "<folder>"`. Until then, tell them where the files are now.

Skip the window only when they already said where to save; then use `--to`. After a later change, ask again, because the saved files are now old.

Finish with links to the saved files and anything still open.
