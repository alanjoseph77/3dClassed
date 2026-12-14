# 3dClassed

Single-file web projects and 3D builds. Every page is one self-contained HTML file. Open it in a browser.

| Folder | What it is | Open |
|---|---|---|
| [`energy-drink-landing/`](energy-drink-landing/) | Scroll-driven energy-drink landing page (original "VOLTA" brand): animated hero, track/sky sections, count-up counter, can picker with live ₹ price. | `energy-drink-landing/index.html` |
| [`portfolio/`](portfolio/) | Freelancer portfolio: lamp pull-cord dark/light switch, flipping role notepad, four doors that open into Web / App / UI-UX / Graphic work pages. Edit the `CONFIG` block for your name, photo and projects. | `portfolio/index.html` |
| [`lego-crane/`](lego-crane/) | LEGO tower crane (44 real parts) designed with [ldraw-nova](https://github.com/anteloc/ldraw-nova), plus an offline 3D viewer with slew / trolley / hook controls. | `lego-crane/tower-crane.html` |
| [`lego-car/`](lego-car/) | LEGO sports car: a classic 4-wide Town roadster (40 parts) built with the `/lego` skill, plus an offline 3D viewer with spinning wheels. | `lego-car/sports-car.html` |
| [`srm-motor/`](srm-motor/) | Interactive isometric figure explaining a switched reluctance motor (6/4, three phases), made with `/anatomy`. | `srm-motor/srm-motor.html` |
| [`srm-teardown/`](srm-teardown/) | 3D simulator of a 6/4 switched reluctance motor: run it, step the phases, explode it. Made with `/teardown`. | `srm-teardown/srm-teardown.html` |
| [`paper-house/`](paper-house/) | A single pop-up papercraft house in a blossom garden. Made with `/papercraft`. | `paper-house/paper-house.html` |
| [`paper-kittens/`](paper-kittens/) | Kids' tap game on the paper house: find five hidden kittens. | `paper-kittens/paper-kittens.html` |
| [`paper-explorer/`](paper-explorer/) | Walk a paper child round a turnable 3D pop-up garden and collect 12 golden stars (keys or thumb stick). | `paper-explorer/paper-explorer.html` |
| [`paper-home/`](paper-home/) | Dollhouse game: earn coins, level up to open rooms, buy and place furniture in a paper house (`?name=Mia` personalises). | `paper-home/paper-home.html` |
| [`train/`](train/) | **Loco Pilot**: drive an Indian-style electric train on 4 real routes (duty slip, India map, signals, speed boards, real stations with Hindi/English boards, timetable and duty report). | `train/train.html` |
| [`fluffy-bird/`](fluffy-bird/) | **Fluffy**: 16 s vertical short film of a fluffy chick that tries to fly (drawn and scored in code with `/make-the-film`). | `fluffy-bird/fluffy.mp4` |
| [`train-stop-video/`](train-stop-video/) | **The Hardest 30 Seconds of a Loco Pilot's Job**: 5 min 36 s 16:9 YouTube explainer (Kokoro AI narration, Loco Pilot stills, pycairo diagrams, captions, coded score). | `train-stop-video/train-stop.mp4` |
| [`how-it-works/`](how-it-works/) | **How It Works** explainer series + reusable kit (`kit/`: Kokoro voice, pycairo diagrams, captions, coded score). Ep 1: what happens in the 2 seconds after you scan a UPI QR (6 min 4 s). Ep 2: how a lift stops exactly at your floor (5 min 26 s). Ep 3: who decides when a traffic light turns green (5 min 39 s). Ep 4: how a fridge makes things cold (6 min 41 s). Ep 5: how your phone finds you offline (4 min 44 s). Ep 6: how a microwave heats food (4 min 50 s). Ep 7: how a touchscreen feels your finger (4 min 23 s). Ep 8: how headphones cancel noise (4 min 14 s). Ep 9: what's inside your phone battery (4 min 55 s). | `how-it-works/ep01-upi/ep01-upi.mp4`, `how-it-works/ep02-lift/ep02-lift.mp4`, `how-it-works/ep03-signals/ep03-signals.mp4`, `how-it-works/ep04-fridge/ep04-fridge.mp4`, `how-it-works/ep05-gps/…` to `how-it-works/ep09-battery/ep09-battery.mp4` |
| [`local-ai/`](local-ai/) | **Local Coder**: a chat app for your own PC that runs a free coding model (Ollama) and uses this repo's skills automatically. | `node local-ai/server.mjs` |
| [`brick-builder/`](brick-builder/) | **Brick Builder**: type what to build (15 objects, any colour, sizes) and watch it assemble brick by brick in 3D. Offline, one HTML file. | `brick-builder/brick-builder.html` |
| [`last-lighthouse-keeper/`](last-lighthouse-keeper/) | **The Last Lighthouse Keeper**: 41 s vertical paper-cut short film (YouTube Shorts), made with `/lemo-opuscar`. | `last-lighthouse-keeper/last-lighthouse-keeper.mp4` |
| [`showup-site/`](showup-site/) | **ShowUp**: a one-page website that sells an appointment-reminder and follow-up automation service (savings calculator, plans, order form). Edit its `CONFIG` block for your WhatsApp, email, prices and payment links. | `showup-site/index.html` |
| [`client-finder/`](client-finder/) | **Client Finder**: a lead tracker with follow-up dates, message templates (WhatsApp, Instagram, email, call), a daily goal and a 14-day plan. Saved on the device only. | `client-finder/index.html` |

`index.html` at the root links to every project.

## Reusable skill

Type **`/lego <your idea>`** (e.g. `/lego a red fire truck`) in Claude Code on this repo. [`.claude/skills/lego/`](.claude/skills/lego/SKILL.md) captures the LEGO workflow so a Claude Code session on this repo can build another model from a description:
setup scripts (LDraw library, LeoCAD, ldraw-nova), design rules, check/render steps, and `mpd_to_html.py`, which converts any LDraw model into a single offline HTML viewer.

## Other skills

- [`.claude/skills/lemo-opuscar/`](.claude/skills/lemo-opuscar/SOURCE.md): **/lemo-opuscar**, short films made entirely in code in 66 styles (watercolor, ukiyo-e, brick toy, pixel RPG...), with narration and music. From [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (MIT).
- [`.claude/skills/anatomy/`](.claude/skills/anatomy/SOURCE.md): **/anatomy**, explains a technical idea as a crafted, interactive isometric machine drawing (SVG / WebGL / 3D). From [wheresryan22/anatomy](https://github.com/wheresryan22/anatomy) (MIT).
- [`.claude/skills/html-anime-*`](tools/html-anime/SOURCE.md): **/html-anime-direct, -timing, -cel, -camera, -render**, short anime drawn in HTML (shot sheet → cel frames → HyperFrames render). Library files in `tools/html-anime/`. From [blixvip/html-anime](https://github.com/blixvip/html-anime) (MIT).
- [`.claude/skills/teardown`](.claude/skills/teardown/SOURCE.md): **/teardown**, builds an interactive 3D simulator of a machine as one offline HTML page (take it apart, live panels, auto tour, optional 60 fps film). Needs a one-time `npm install && npx playwright install chromium`. From [elvarofficial/teardown](https://github.com/elvarofficial/teardown) (MIT).
- [`.claude/skills/papercraft`](.claude/skills/papercraft/SOURCE.md): **/papercraft**, builds scenes, pages, games, animations and videos in a handmade pop-up paper-card style (three.js or 2D, any frame size, optional MP4 capture). Needs Python 3 + numpy + Pillow for its scripts. From [xikhar/papercraft](https://github.com/xikhar/papercraft) (MIT).
- [`.claude/skills/make-the-film`](.claude/skills/make-the-film/SOURCE.md): **/make-the-film**, a short method for making a short film or motion piece from one line: you build your own renderer and a synced score in code, make a workprint early, then look, fix and verify the delivered file. Example prompts in `EXAMPLE-PROMPTS.md`. From [JamesDimachkie/make-the-film](https://github.com/JamesDimachkie/make-the-film) (Apache-2.0).
- [`.claude/skills/page-flip-book/`](.claude/skills/page-flip-book/SKILL.md): **/page-flip-book**, books and portfolios whose pages bend like paper when dragged (CSS 3D strip chain), with a tested example. Original write-up of the technique from Meng To's [sketchbook](https://github.com/MengTo/sketchbook) (no code copied: that repo has no licence).
- [`.claude/skills/gsap-*`](.claude/skills/gsap-core/SOURCE.md): **/gsap-core, -timeline, -scrolltrigger, -plugins, -utils, -react, -frameworks, -performance**, the eight official GSAP skills (tweens, timelines, ScrollTrigger, SplitText and other plugins, React, Vue, Svelte, performance). From [greensock/gsap-skills](https://github.com/greensock/gsap-skills) (MIT, copied unchanged).
- [`.claude/skills/gsap-library/`](.claude/skills/gsap-library/SOURCE.md): **/gsap-library**, original notes on installing GSAP, its licence and imports, plus a tested offline example page (`example/reference-site.html`) that combines GSAP, ScrollTrigger, SplitText, Lenis and Vanta.
- [`.claude/skills/lenis/`](.claude/skills/lenis/SOURCE.md): **/lenis**, smooth scrolling and syncing it with GSAP ScrollTrigger. Original write-up of [darkroomengineering/lenis](https://github.com/darkroomengineering/lenis) (MIT; no code copied).
- [`.claude/skills/vanta/`](.claude/skills/vanta/SOURCE.md): **/vanta**, animated WebGL backgrounds (waves, net, fog, birds, globe...) with cleanup, performance and reduced-motion rules. Original write-up of [tengbao/vanta](https://github.com/tengbao/vanta) (MIT; no code copied).
- [`.claude/skills/react-bits/`](.claude/skills/react-bits/SOURCE.md): **/react-bits**, a guide to the 215+ free animated React components in [DavidHDev/react-bits](https://github.com/DavidHDev/react-bits) (MIT + Commons Clause; reference only, no files copied).
