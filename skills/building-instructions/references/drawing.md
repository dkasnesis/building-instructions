# Instructions drawn from somebody else's video

The video is only watched, to learn how the model is built. Every picture on the pages is drawn here, from the LDraw part shapes that come with BrickLink Studio. `examples/sleigh.py` (99 pieces) and `examples/snowman.py` (127 pieces) were made this way: read one before you start, they are the best guide to the model file.

Needs BrickLink Studio (free, bricklink.com/v3/studio). `check_setup.py` says whether it is there. Without it, tell the user and ask whether to install it or to take photos of the build. Only LEGO system, Technic, WeDo and SPIKE parts are well covered; look for the parts of a Duplo model before promising anything.

This is much more work than photos: about 40 steps is normal. Say so at the start.

## 1. Watch

Open the link in a browser you control. Refuse optional cookies. Watching is all that is needed: no download, no sign-in. Paste the whole of `scripts/online_video.js` into the page with the browser's JavaScript tool, then:

- `await holdVideo(57)`, with the length in seconds that the page states. It waits up to 25 s for an advert to end. If it answers `ready: false`, call it again.
- `await moments([2, 6, 10, ...], 3, 215)` puts those moments on one sheet over the page; take a screenshot. The numbers are columns and picture width: keep columns x width below the page width.
- `await changes(30, 57, 0.5)` lists the stretches in which the picture stands still. Pages shown for a second or less need steps of 0.25 to 0.5. It stops after 22 s of work and gives `nextSecond` to continue from.
- `await zoom([[34.2, 0, 0.1, 0.5], [34.2, 0.5, 0.1, 0.5]], 2, 570)` enlarges parts of a moment: time, left, top and width as 0-1.

For a video file on disk use `video.py steps` and `look` instead.

Write down for every step: the parts with colour and count, where each goes counted in studs, and the view. Many videos show a parts list; keep it for the check in section 4. Do not guess what you cannot read, zoom in.

## 2. Find the parts

`D` is `scripts/draw/draw.py`.

- `python "D" find plate 2 x 4` gives part numbers (the first search builds a list, about a minute). Names are plain LDraw names, so the word WeDo finds nothing: Smarthub `19071c01`, WeDo motor `21980`, WeDo motion sensor `20844`.
- `python "D" show 3001:4 3020:322` draws parts as number:colour into `parts.png` in the current folder. Compare with the video.

Colours: 0 black, 1 blue, 2 green, 4 red, 14 yellow, 15 white, 19 tan, 27 lime, 41 clear blue, 47 clear, 71 light grey, 72 dark grey, 191 bright orange, 322 azure.

## 3. The model file

Write `model.py` in the work folder, starting with `from dsl import *` and `m = Model()`. `m` must keep that name.

Units: a stud is 20, a brick 24 high, a plate 8. **x goes right, y goes DOWN, z goes away from you.** So one brick higher is `y - 24`. The origin of a brick or plate is the centre of its top face, without the studs. A 2 x 4 lies along x; turn it by 90 to lie along z.

| write | meaning |
|---|---|
| `P(part, colour, x, y, z, R)` | one part. `R` is a turn in degrees around the upright axis, or a matrix |
| `M(x="z", y="y")` | matrix from where two axes of the part end up |
| `Rx(d)`, `Ry(d)`, `Rz(d)` | matrices for a tilt in degrees |
| `m.step("base", [P(...), ...], az=-40, el=28, note="...")` | one page: these parts are added to the group "base" |
| `m.attach("base", "arm", R, (x, y, z), az=..., baz=...)` | one page: the finished group "arm" goes onto "base". `baz` is its view in the parts box |
| `flip=True` | shows the group upside down, for parts that go underneath |
| `m.step("base", [], box=[], final=True)` | last line: the finished model |
| `HERO = (az, el)`, `SIDES = [(az, el), (az, el)]` | views for the cover and last page |

Views: `az=-40` shows the front on the left and the right side on the right; `az=40` the front on the right and the left side on the left; `az=-140` is from behind. Keep one view as long as the new parts can be seen; a big change puts a "turn it round" icon on the page by itself.

At most four different parts per step. Build separate groups for things that are built separately, as the video does.

## 4. Check while you build

- `python "D" sheet model.py 1 12` draws steps 1 to 12, with new parts outlined red. Do this every few steps and hold it against the video: studs in the right place, nothing floating, nothing inside another part. A mistake in step 3 moves everything after it.
- `python "D" count model.py` counts the parts. Compare with the video's list, or with your notes. The numbers must match, or you must know why.

## 5. Pages

Write `plan.json` in the work folder with `title` and `color`. Then:

1. `python "D" final model.py plan.json` draws all pictures and fills in the steps. Leave `cut.py` out: there are no backgrounds to remove.
2. Cover: real photos as in section 4 of SKILL.md, or leave `real` as it is, two more views of the model.
3. `python "S/build.py" plan.json`, then the preview, the question, the PDF and the question where to save, exactly as in sections 6 to 8 of SKILL.md. After a change in the model, run `final` again first.

Tell the user together with the preview: the pictures are drawn, not taken from the video; who made the original model and the link, so they can credit it; cables are not drawn; which steps were hard to see. Suggest building it once from the pages before a lesson.
