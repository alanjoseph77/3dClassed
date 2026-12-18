# React Native, Explained

A YouTube course that takes beginners to advanced React Native, one short episode at a time (16:9, 1080p, AI voice, captions, coded music).
Every code snippet on screen is checked to parse as JavaScript/JSX with Babel before rendering.

| Ep | Topic | Length | File |
|---|---|---|---|
| 1 | What React Native is, how it works (two worlds, native views, Expo, Fast Refresh) | 3:46 | `ep01-intro/ep01-intro.mp4` |
| 2 | Components and JSX (functions, Babel, the three JSX rules, core components, the component tree) | 3:33 | `ep02-components/ep02-components.mp4` |
| 3 | Props (inputs, destructuring, any value, children, the rules, `map` + `key`) | 3:21 | `ep03-props/ep03-props.mp4` |
| 4 | State and `useState` (why a plain variable fails, the setter, rules, state + props) | 3:26 | `ep04-state/ep04-state.mp4` |
| 5 | Styling and Flexbox (style objects, `StyleSheet`, axes, justify/align, `flex: 1`, spacing) | 3:21 | `ep05-styling/ep05-styling.mp4` |
| 6 | Lists with `FlatList` (virtualization, the three props, extras, common mistakes) | 3:26 | `ep06-flatlist/ep06-flatlist.mp4` |

Planned next: 7 buttons + TextInput (a to-do app), 8 `useEffect` and fetching data, 9 navigation, 10 Context,
11 performance (`memo`, `useCallback`, list tuning), 12 under the hood (JSI, Fabric, TurboModules, native modules, EAS builds).

## How it is made

Uses the How It Works kit (`../how-it-works/kit/`) plus `rnkit.py`, the code layer for this series:
an editor panel with syntax colours and typed reveal, line highlights and notes for each narration line, a phone mock that shows
the result, and generic scenes (`bullets`, `diagram`, `term`, `big`, `compare`). Each episode folder has `lines.py` (script) and
`episode.py` (SPEC of scenes, one step per narration line).

```bash
python3 ../how-it-works/kit/tts.py epNN-x <kokoro model.onnx> <voices.bin>   # narration → build/
python3 ../how-it-works/kit/preview.py epNN-x sheet.png                    # quick contact sheet
bash ../how-it-works/kit/build.sh epNN-x                                   # 1080p master → epNN-x/epNN-x.mp4
```

React Native is named as a fact; no React or React Native logos are used. Fonts: Inter and JetBrains Mono (OFL).
