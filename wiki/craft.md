# Craft rules (every Lever plug-in; George, Lilt v3 brief, 12 Dec 2026)
1. Spaced capitals only for the product name, group captions and the header labels. Control names are sentence case.
2. One letter-spacing for captions (0.16 em) and one for the product name (0.30 em). No other tracking.
3. Values are in Plex Mono, and they never jump in width as they change.
4. Everything sits on whole or half pixels at 100 %. No blurry 1 px lines.
5. Light comes from the top left everywhere: highlights on top and left edges, shadows below.
6. One accent (ochre) for state and selection, and nothing decorative in it.
7. Text is UTF-8 safe (`juce::String::fromUTF8` or `CharPointer_UTF8`). Garbled characters are a failure.
8. Every state in the states sheet exists. No JUCE default shows anywhere (popup menus, tooltips, scrollbars, focus outlines).
Also: the font subsets have no ● ○ ▾; LeverLook draws them as shapes (`dot`, `downTriangle`).
