#pragma once
// LeverLook: the Lever Studios made-object look (George, 12 Dec 2026; Lilt is the pilot, Scatter and Imprint follow).
// v3: the materials are rendered images (brushed plate, walnut cheeks, knob bodies), the logo is the real vector, and
// everything else is drawn here to match the design sources (Lilt: design/target.html and design/states.html).
//
// Lives in ~/claude/lever-design, the one copy for every Lvrs plug-in: include it from there, never copy it
// (George, 12 Dec 2026). Header-only, JUCE only. CMake: cmake/LeverDesign.cmake (lever_design + lever_design_assets).
//
// Needs the assets as JUCE binary data in a namespace LeverAssets (header LeverAssets.h), found by file name:
//   fonts  barlow-latin-500/600-normal.ttf, barlow-condensed-latin-500/600-normal.ttf, ibm-plex-mono-latin-400/500-normal.ttf
//          (SIL OFL 1.1, Latin subsets: no ● ○ ▾, so those are drawn as shapes)
//   images plate-alu@2x.png, walnut-left@2x.png, walnut-right@2x.png, knob-72@2x.png, knob-56@2x.png, knob-44@2x.png
//   logo   aperture.svg (one path, used as is)
//
// Sizes and positions are CSS px, as in the design sources; `top` in the text helpers is the CSS top of the line box.
//
// Use: one LeverLook per editor (setLookAndFeel, and setLookAndFeel (nullptr) in the destructor). Per-control options
// are component properties:
//   kKnob    on a rotary: 72, 56 or 44, the knob size (the body image is drawn larger, with its shadow)
//   kPointer on a rotary: the pointer colour as an ARGB int (default dark)
//   kBipolar on a linear slider: a heavy centre tick
//   kStyle   on a TextButton: "key" (a raised key, dark with ochre text when on) or "segment" (one side of a switch)
// A linear slider is laid out as: the slot kSlotPad in from each side, its top kSlotTop down; give it height kSliderH.
// For Spotlight, set spotlight.style from spotlightStyle() and paintGlow to LeverLook::spotlightGlow.

#include "LeverAssets.h"

#include <juce_gui_basics/juce_gui_basics.h>

#include <algorithm>
#include <cstring>
#include <array>
#include <map>
#include <vector>

namespace lvrs
{
enum class Finish { Aluminium, Graphite };

struct Palette
{
    juce::Colour engrave, title, value, valueShadow;          // on the plate
    juce::Colour accent, early, straight;                      // state and selection, early, on the grid
    juce::Colour wellText, wellDim, wellCaption, menuText;     // in the dark wells
    juce::Colour gridEdge, gridBeat, gridTick;                 // the display's grid
    juce::Colour pointer, ticks, seam, track, slot, slotTick, slotCentre;
    // Added 12 Dec 2026 with Graphite (Scatter): labels, the engraving's two edges, the seam's light side, layer colours
    juce::Colour label, engraveAbove, engraveBelow, seamLight;
    juce::Colour layerA, layerB;   // two-layer instruments: data colours, never state (George, 12 Dec 2026)
};

inline const Palette& palette (Finish f)
{
    static const Palette alu {
        juce::Colour (0xff4a4944), juce::Colour (0xff3b3a36), juce::Colour (0xff2b2b29), juce::Colours::white.withAlpha (0.5f),
        juce::Colour (0xffd39a3f), juce::Colour (0xff7f9dbb), juce::Colour (0xffe7e9ee),
        juce::Colour (0xffa3a6ab), juce::Colour (0xff6b6e74), juce::Colour (0xff8b8e94), juce::Colour (0xffc9ccd1),
        juce::Colour (0xff5e6268), juce::Colour (0xff363940), juce::Colour (0xff2a2d32),
        juce::Colour (0xffeeeeea) /* pointer: white paint on the two-tone caps (K39) */, juce::Colour (0xff5f5e59), juce::Colour (0xffa6a59f), juce::Colour (0xffa4a39d),
        juce::Colour (0xff2d2d2b), juce::Colour (0xff77766f), juce::Colour (0xff3f3e3a),
        juce::Colour (0xff4a4944), juce::Colours::black.withAlpha (0.12f), juce::Colours::white.withAlpha (0.62f), juce::Colours::white.withAlpha (0.7f),
        juce::Colour (0xff9d8fe0), juce::Colour (0xff84c7a8)
    };
    // Graphite (George's Scatter design, 12 Dec 2026): black anodised, bead-blasted; labels cut pale, the shadow on top.
    static const Palette graphite {
        juce::Colour (0xff8e939a), juce::Colour (0xffe4e6ea), juce::Colour (0xffe4e6ea), juce::Colours::transparentBlack,
        juce::Colour (0xffd39a3f), juce::Colour (0xff7f9dbb), juce::Colour (0xffe7e9ee),
        juce::Colour (0xffa3a6ab), juce::Colour (0xff6b6e74), juce::Colour (0xff8b8e94), juce::Colour (0xffc9ccd1),
        juce::Colour (0xff5e6268), juce::Colour (0xff363940), juce::Colour (0xff2a2d32),
        juce::Colour (0xffd9dadc), juce::Colour (0xff6b6f76), juce::Colour (0xff151618), juce::Colour (0xff141517),
        juce::Colour (0xff141517), juce::Colour (0xff6b6f76), juce::Colour (0xff8b8e94),
        juce::Colour (0xffb4b8be), juce::Colours::black.withAlpha (0.75f), juce::Colours::white.withAlpha (0.06f), juce::Colours::white.withAlpha (0.07f),
        juce::Colour (0xff9d8fe0), juce::Colour (0xff84c7a8)
    };
    return f == Finish::Aluminium ? alu : graphite;
}

// ---- assets -------------------------------------------------------------------------------------------------------
inline const char* resource (const char* fileName, int& size)
{
    for (int i = 0; i < LeverAssets::namedResourceListSize; ++i)
        if (juce::String (LeverAssets::originalFilenames[i]).endsWith (fileName))
            return LeverAssets::getNamedResource (LeverAssets::namedResourceList[i], size);
    jassertfalse;   // an asset missing from the binary data
    size = 0;
    return nullptr;
}

inline juce::Image image (const char* fileName)
{
    int size = 0;
    const char* data = resource (fileName, size);
    return data != nullptr ? juce::ImageCache::getFromMemory (data, size) : juce::Image();
}

// Draw an image into r with high-quality resampling (the images are 2x: downsampled at 100 %, 1:1 at 200 %).
inline void drawImage (juce::Graphics& g, const juce::Image& img, juce::Rectangle<float> r)
{
    juce::Graphics::ScopedSaveState s (g);
    g.setImageResamplingQuality (juce::Graphics::highResamplingQuality);
    g.drawImage (img, r, juce::RectanglePlacement::stretchToFit);
}

// Draw a 2x image stretched over r keeping its corners: a 9-slice, the corner squares `inset` px (at 1x) wide.
// The nine pieces are cut into images of their own once per image and inset.
// Found 14 Dec (the "blank in a cached layer" gap of 13 Dec): juce::Graphics::drawImage draws at the current
// colour's alpha, so a part drawn after, say, a seam's 7 % white line came out at 7 %. The kit's parts now set full
// opacity first (drawNine, Kit's images). drawImage itself is left alone: GlassLayer sets its opacity before it.
inline void drawNine (juce::Graphics& g, const juce::Image& img, juce::Rectangle<float> r, float inset)
{
    if (! img.isValid()) return;
    const int iw = img.getWidth(), ih = img.getHeight(), s = juce::roundToInt (inset * 2.0f);
    const int sx[4] = { 0, s, iw - s, iw }, sy[4] = { 0, s, ih - s, ih };
    static std::map<std::pair<const void*, int>, std::array<juce::Image, 9>> cut;
    auto& pieces = cut[{ img.getPixelData().get(), s }];
    if (! pieces[0].isValid())
        for (int j = 0; j < 3; ++j)
            for (int i = 0; i < 3; ++i)
            {
                const int w = std::max (1, sx[i + 1] - sx[i]), h = std::max (1, sy[j + 1] - sy[j]);
                juce::Image piece (juce::Image::ARGB, w, h, true);
                juce::Graphics pg (piece);
                pg.drawImageAt (img, -sx[i], -sy[j]);
                pieces[(size_t) (j * 3 + i)] = piece;
            }
    const float dx[4] = { r.getX(), r.getX() + inset, r.getRight() - inset, r.getRight() };
    const float dy[4] = { r.getY(), r.getY() + inset, r.getBottom() - inset, r.getBottom() };
    juce::Graphics::ScopedSaveState ss (g);
    g.setOpacity (1.0f);   // a part is solid: drawImage takes the current colour's alpha (see the note above)
    g.setImageResamplingQuality (juce::Graphics::highResamplingQuality);
    for (int j = 0; j < 3; ++j)
        for (int i = 0; i < 3; ++i)
            if (dx[i + 1] > dx[i] && dy[j + 1] > dy[j])
                g.drawImage (pieces[(size_t) (j * 3 + i)], { dx[i], dy[j], dx[i + 1] - dx[i], dy[j + 1] - dy[j] }, juce::RectanglePlacement::stretchToFit);
}

// The kit's keys, switches and lamps (render/kit/export_assets.py). Each image carries a 3 px margin round the part
// (its shadow), so it is drawn over the part's rectangle grown by 3. Graphite parts are named g..., aluminium ones a...
// (the same parts cut into the brushed plate, Lilt); the finish defaults to Graphite.
struct Kit
{
    static void solid (juce::Graphics& g, const juce::Image& img, juce::Rectangle<float> r)   // a part: full opacity
    {
        juce::Graphics::ScopedSaveState ss (g);
        g.setOpacity (1.0f);
        drawImage (g, img, r);
    }
    static constexpr float margin = 3.0f;
    static juce::String prefix (Finish f) { return f == Finish::Aluminium ? "a" : "g"; }
    static juce::Image part (Finish f, const char* name) { return image ((prefix (f) + name).toRawUTF8()); }
    static void key (juce::Graphics& g, juce::Rectangle<float> r, bool pressed, Finish f = Finish::Graphite)
    {
        drawNine (g, part (f, pressed ? "key-down@2x.png" : "key-up@2x.png"), r.expanded (margin), margin + 4.0f);
    }
    static void track (juce::Graphics& g, juce::Rectangle<float> r, Finish f = Finish::Graphite)            // r: the switch's whole rectangle
    {
        drawNine (g, sized ((prefix (f) + "track-").toRawUTF8(), r.getHeight()), r.expanded (margin), margin + r.getHeight() * 0.5f);
    }
    static void slider (juce::Graphics& g, juce::Rectangle<float> r, Finish f = Finish::Graphite)           // r: the selected segment (track less 2 px)
    {
        drawNine (g, sized ((prefix (f) + "slider-").toRawUTF8(), r.getHeight() + 4.0f), r.expanded (margin), margin + r.getHeight() * 0.5f);
    }
    static void display (juce::Graphics& g, juce::Rectangle<float> r, Finish f = Finish::Graphite)          // a display window (K21); words and chevron are code
    {
        drawNine (g, part (f, "display@2x.png"), r.expanded (margin), margin + 3.0f);
    }
    // A screen well rendered at its real size (gscreen-W-H@2x.png, screens.md layers 1-2: housing and LCD backing).
    // Returns false when no render of that size exists, so the caller can draw its own.
    static bool screen (juce::Graphics& g, juce::Rectangle<float> r, Finish f = Finish::Graphite)
    {
        const auto img = screenImage (r, false, f);
        if (! img.isValid()) return false;
        solid (g, img, r.expanded (screenMargin));
        return true;
    }
    static constexpr float screenMargin = 6.0f;
    static juce::Image screenImage (juce::Rectangle<float> r, bool glass, Finish f = Finish::Graphite)
    {
        const juce::String name = prefix (f) + "screen-" + juce::String (juce::roundToInt (r.getWidth())) + "-" + juce::String (juce::roundToInt (r.getHeight()))
                                  + (glass ? "-glass" : "") + "@2x.png";
        for (int i = 0; i < LeverAssets::namedResourceListSize; ++i)
            if (juce::String (LeverAssets::originalFilenames[i]).endsWith (name)) return image (name.toRawUTF8());
        return {};
    }
    static void lamp (juce::Graphics& g, float cx, float cy, bool on)
    {
        static const juce::Image off = image ("glamp-off@2x.png"), lit = image ("glamp-on@2x.png");
        solid (g, on ? lit : off, juce::Rectangle<float> (10.0f, 10.0f).withCentre ({ cx, cy }));
    }
    // Aluminium only (K31): a screw centred on (cx, cy), one of four turns.
    static void screw (juce::Graphics& g, float cx, float cy, int turn)
    {
        solid (g, image (("ascrew-" + juce::String (turn & 3) + "@2x.png").toRawUTF8()), juce::Rectangle<float> (12.0f, 12.0f).withCentre ({ cx, cy }));
    }
    // The slider slot (K23) and thumb (K32 aluminium, K23 graphite); the finish defaults to Aluminium (Lilt's callers).
    static void slot (juce::Graphics& g, juce::Rectangle<float> r, Finish f = Finish::Aluminium)
    {
        drawNine (g, part (f, "slot@2x.png"), r.expanded (margin), margin + 3.0f);
    }
    static void thumb (juce::Graphics& g, juce::Rectangle<float> r, Finish f = Finish::Aluminium)
    {
        solid (g, part (f, "thumb@2x.png"), r.expanded (margin));
    }

private:
    static juce::Image sized (const char* stem, float h)                     // rendered at 24, 26, 28, 30 px high
    {
        const int hs[] = { 24, 26, 28, 30 };
        int best = 24;
        for (int v : hs) if (std::abs ((float) v - h) < std::abs ((float) best - h)) best = v;
        static std::map<juce::String, juce::Image> cache;
        const auto name = juce::String (stem) + juce::String (best) + "@2x.png";
        auto& img = cache[name];
        if (! img.isValid()) img = image (name.toRawUTF8());
        return img;
    }
};

// The glass over a screen (screens.md layer 4, S4: the same soft light over the top-left corner on every instrument):
// only reflections, laid over the live content. Give it the screen's rectangle; it takes no mouse clicks.
class GlassLayer : public juce::Component
{
public:
    explicit GlassLayer (float opacity = 0.35f) : alpha (opacity) { setInterceptsMouseClicks (false, false); setOpaque (false); }
    void setScreen (juce::Rectangle<int> screen, Finish f = Finish::Graphite)
    {
        img = Kit::screenImage (screen.toFloat(), true, f);
        setBounds (screen.expanded ((int) Kit::screenMargin));
    }
    void paint (juce::Graphics& g) override
    {
        if (! img.isValid()) return;
        g.setOpacity (alpha);
        drawImage (g, img, getLocalBounds().toFloat());
    }

private:
    juce::Image img;
    float alpha;
};

// ---- display types (phase 5, the hero screens; wiki/screens.md) -----------------------------------------------
// The degraded LCD (Splinter, S6): the live content is drawn into an image, then shown with ghosting (the last frames
// fade instead of vanishing), a slow sideways shimmer through 2 px rows, a band that rolls down the screen pushed a
// little further, a one-frame tear now and then, a faint pixel grid and a slight flicker. Tuned by George on the LCD
// bench (two seconds of the real buffer view): between presets A and B. Values are per the bench (its frames at 30 a
// second); ghost is the share of the panel kept from one 1/30 s frame to the next.
//   lcd.advance (dt)   once per frame from the plug-in's timer (moves time, decides tears)
//   lcd.paint (g, area, [&] (juce::Graphics& c) { ...draw the content... })   in the content's paint
class LcdFx
{
public:
    struct Settings { float ghost = 0.45f, wobble = 0.5f, roll = 0.38f, tear = 0.1f, grid = 0.04f, flicker = 0.015f; int pitch = 2; };
    Settings s;

    void advance (double dt)
    {
        t += dt; fresh = true;
        tearLeft -= dt;
        if (tearLeft <= 0.0 && s.tear > 0.0f && rng.nextFloat() < s.tear * (float) dt)
        {
            tearLeft = 1.0 / 30.0;   // one bench frame
            tearH = 6.0f + rng.nextFloat() * 15.0f;
            tearDx = (rng.nextBool() ? -1.0f : 1.0f) * (3.0f + rng.nextFloat() * 5.0f) * (0.5f + s.wobble);
            tearY = -1.0f;   // placed on the next paint, when the height is known
        }
    }

    template <typename Draw>
    void paint (juce::Graphics& g, juce::Rectangle<int> area, float radius, Draw&& draw)
    {
        const float k = g.getInternalContext().getPhysicalPixelScaleFactor();
        const int w = juce::roundToInt ((float) area.getWidth() * k), h = juce::roundToInt ((float) area.getHeight() * k);
        if (w <= 0 || h <= 0) return;
        if (frame.getWidth() != w || frame.getHeight() != h)
        {
            frame = juce::Image (juce::Image::ARGB, w, h, true, juce::SoftwareImageType());
            acc = juce::Image (juce::Image::ARGB, w, h, true, juce::SoftwareImageType());
            out = juce::Image (juce::Image::ARGB, w, h, true);
            fresh = true;
        }
        if (fresh)
        {   // a new frame: the content, then onto the panel (what's there fades by the ghost share for the time passed)
            frame.clear (frame.getBounds());
            { juce::Graphics fg (frame); fg.addTransform (juce::AffineTransform::scale (k)); draw (fg); }
            const float keep = s.ghost <= 0.0f ? 0.0f : std::pow (s.ghost, (float) juce::jlimit (0.0, 1.0, (t - lastT) * 30.0));
            lastT = t;
            if (keep <= 0.0f) acc.clear (acc.getBounds()); else acc.multiplyAllAlphas (keep);
            { juce::Graphics ag (acc); ag.drawImageAt (frame, 0, 0); }
            shift (w, h, k);
            fresh = false;
        }
        juce::Graphics::ScopedSaveState ss (g);
        juce::Path clip; clip.addRoundedRectangle (area.toFloat(), radius);
        g.reduceClipRegion (clip);
        g.setOpacity (1.0f - s.flicker * (0.5f + 0.5f * noise ((float) t * 9.0f)));
        g.drawImage (out, area.toFloat(), juce::RectanglePlacement::stretchToFit);
        if (s.grid > 0.0f)
        {   // 1 px dark lines (at the screen's own pixels) every `pitch` UI px
            const int n = juce::jmax (2, juce::roundToInt ((float) s.pitch * k));
            if (tile.getWidth() != n)
            {
                tile = juce::Image (juce::Image::ARGB, n, n, true);
                juce::Graphics tg (tile); tg.setColour (juce::Colours::black);
                tg.fillRect (0, n - 1, n, 1); tg.fillRect (n - 1, 0, 1, n - 1);
            }
            juce::FillType ft (tile, juce::AffineTransform::scale (1.0f / k).translated ((float) area.getX(), (float) area.getY()));
            ft.setOpacity (juce::jmin (1.0f, s.grid * 4.0f));
            g.setOpacity (1.0f);
            g.setFillType (ft);
            g.fillRect (area);
        }
    }

private:
    // the rows of the panel, each pushed sideways (whole screen pixels), into the image that's shown
    void shift (int w, int h, float k)
    {
        const float H = (float) h / k;   // UI px
        if (tearLeft > 0.0 && tearY < 0.0f) tearY = rng.nextFloat() * (H - tearH);
        const float rollY = (float) (std::fmod (t * 0.18, 1.4) - 0.2) * H;
        juce::Image::BitmapData src (acc, juce::Image::BitmapData::readOnly), dst (out, juce::Image::BitmapData::writeOnly);
        for (int py = 0; py < h; ++py)
        {
            const float y = std::floor ((float) py / k / 2.0f) * 2.0f;   // 2 UI px rows, as on the bench
            float dx = s.wobble * 0.5f * noise (y * 0.024f + (float) t * 1.3f) * (0.6f + 0.4f * noise ((float) t * 0.4f + 9.0f));
            const float d = std::abs (y - rollY) / 20.0f;
            if (d < 1.0f) dx += s.roll * 2.5f * (1.0f - d * d);
            if (tearLeft > 0.0 && y >= tearY && y < tearY + tearH) dx += tearDx;
            const int off = juce::roundToInt (dx * k);
            auto* o = dst.getLinePointer (py); auto* i = src.getLinePointer (py);
            const int ps = dst.pixelStride;
            std::memset (o, 0, (size_t) (w * ps));
            const int from = std::max (0, -off), to = std::min (w, w - off);
            if (to > from) std::memcpy (o + (from + off) * ps, i + from * src.pixelStride, (size_t) ((to - from) * ps));
        }
    }
    static float hash (int i) { const float x = std::sin ((float) i * 127.1f) * 43758.5453f; return x - std::floor (x); }
    static float noise (float x)
    {
        const int i = (int) std::floor (x); const float f = x - (float) i, sm = f * f * (3.0f - 2.0f * f);
        return (hash (i) * (1.0f - sm) + hash (i + 1) * sm) * 2.0f - 1.0f;
    }
    juce::Image frame, acc, out, tile;
    double t = 0.0, lastT = 0.0, tearLeft = 0.0;
    float tearY = -1.0f, tearH = 0.0f, tearDx = 0.0f;
    bool fresh = true;
    juce::Random rng;
};

// The OLED (Scatter's cloud, S8): true black, the content's colours a little richer, a soft glow under everything
// lit (a blurred copy drawn beneath, as screens.md says), a very faint pixel grid. No trail: an OLED holds nothing.
// Claude's call after the OLED bench (George: "all very subtle, I don't really have a strong opinion"): preset B.
//   oled.paint (g, area, radius, [&] (juce::Graphics& c) { ...draw the content... })   in the content's paint
class OledFx
{
public:
    struct Settings { float bloom = 0.4f, radius = 6.0f, vivid = 1.15f, lift = 0.0f, grid = 0.015f; };
    Settings s;

    template <typename Draw>
    void paint (juce::Graphics& g, juce::Rectangle<int> area, float corner, Draw&& draw)
    {
        const float k = g.getInternalContext().getPhysicalPixelScaleFactor();
        const int w = juce::roundToInt ((float) area.getWidth() * k), h = juce::roundToInt ((float) area.getHeight() * k);
        if (w <= 0 || h <= 0) return;
        if (frame.getWidth() != w || frame.getHeight() != h) frame = juce::Image (juce::Image::ARGB, w, h, true, juce::SoftwareImageType());
        frame.clear (frame.getBounds());
        { juce::Graphics fg (frame); fg.addTransform (juce::AffineTransform::scale (k)); draw (fg); }
        if (! juce::approximatelyEqual (s.vivid, 1.0f)) saturate (frame, s.vivid);

        juce::Graphics::ScopedSaveState ss (g);
        juce::Path clip; clip.addRoundedRectangle (area.toFloat(), corner);
        g.reduceClipRegion (clip);
        if (s.lift > 0.0f) { g.setColour (juce::Colours::white.withAlpha (s.lift)); g.fillRect (area); }
        if (s.bloom > 0.0f)
        {   // the glow: the frame shrunk by about the glow's size, drawn back stretched (smooth), beneath the content
            const int f = juce::jmax (2, juce::roundToInt (s.radius * k * 0.75f));
            const int sw = juce::jmax (1, w / f), sh = juce::jmax (1, h / f);
            if (small.getWidth() != sw || small.getHeight() != sh) small = juce::Image (juce::Image::ARGB, sw, sh, true, juce::SoftwareImageType());
            shrink (frame, small, f);   // an averaged shrink and a light blur (a resampled draw only picks samples)
            g.setImageResamplingQuality (juce::Graphics::highResamplingQuality);
            g.setOpacity (juce::jmin (1.0f, s.bloom * 1.6f));
            g.drawImage (small, area.toFloat(), juce::RectanglePlacement::stretchToFit);
            g.setOpacity (1.0f);
        }
        g.drawImage (frame, area.toFloat(), juce::RectanglePlacement::stretchToFit);
        if (s.grid > 0.0f)
        {
            const int n = juce::jmax (2, juce::roundToInt (2.0f * k));
            if (tile.getWidth() != n)
            {
                tile = juce::Image (juce::Image::ARGB, n, n, true);
                juce::Graphics tg (tile); tg.setColour (juce::Colours::black);
                tg.fillRect (0, n - 1, n, 1); tg.fillRect (n - 1, 0, 1, n - 1);
            }
            juce::FillType ft (tile, juce::AffineTransform::scale (1.0f / k).translated ((float) area.getX(), (float) area.getY()));
            ft.setOpacity (juce::jmin (1.0f, s.grid * 4.0f));
            g.setFillType (ft);
            g.fillRect (area);
        }
    }

private:
    // Each small pixel is the average of an f x f block of the frame (premultiplied, so colour and alpha stay together),
    // then one 3-tap blur each way so the glow has no edges when it's stretched back.
    static void shrink (const juce::Image& src, juce::Image& dst, int f)
    {
        juce::Image::BitmapData in (src, juce::Image::BitmapData::readOnly), out (dst, juce::Image::BitmapData::writeOnly);
        const int sw = dst.getWidth(), sh = dst.getHeight();
        std::vector<float> acc ((size_t) (sw * sh * 4), 0.0f);
        for (int y = 0; y < sh * f && y < in.height; ++y)
        {
            const auto* p = reinterpret_cast<const juce::PixelARGB*> (in.getLinePointer (y));
            float* row = acc.data() + (size_t) ((y / f) * sw * 4);
            for (int x = 0; x < sw * f && x < in.width; ++x)
            {
                float* c = row + (x / f) * 4;
                c[0] += p[x].getAlpha(); c[1] += p[x].getRed(); c[2] += p[x].getGreen(); c[3] += p[x].getBlue();
            }
        }
        const float n = 1.0f / (float) (f * f);
        std::vector<float> tmp (acc.size());
        const auto at = [&] (const std::vector<float>& v, int x, int y, int c) { return v[(size_t) ((juce::jlimit (0, sh - 1, y) * sw + juce::jlimit (0, sw - 1, x)) * 4 + c)]; };
        for (int y = 0; y < sh; ++y) for (int x = 0; x < sw; ++x) for (int c = 0; c < 4; ++c)
            tmp[(size_t) ((y * sw + x) * 4 + c)] = (at (acc, x - 1, y, c) + 2.0f * at (acc, x, y, c) + at (acc, x + 1, y, c)) * 0.25f;
        for (int y = 0; y < sh; ++y)
        {
            auto* o = reinterpret_cast<juce::PixelARGB*> (out.getLinePointer (y));
            for (int x = 0; x < sw; ++x)
            {
                float v[4];
                for (int c = 0; c < 4; ++c) v[c] = (at (tmp, x, y - 1, c) + 2.0f * at (tmp, x, y, c) + at (tmp, x, y + 1, c)) * 0.25f * n;
                const auto a = (juce::uint8) juce::jlimit (0, 255, juce::roundToInt (v[0]));
                const auto q = [&] (float c) { return (juce::uint8) juce::jlimit (0, (int) a, juce::roundToInt (c)); };
                o[x].setARGB (a, q (v[1]), q (v[2]), q (v[3]));
            }
        }
    }
    static void saturate (juce::Image& img, float amount)
    {
        juce::Image::BitmapData d (img, juce::Image::BitmapData::readWrite);
        for (int y = 0; y < d.height; ++y)
        {
            auto* p = reinterpret_cast<juce::PixelARGB*> (d.getLinePointer (y));
            for (int x = 0; x < d.width; ++x, ++p)
            {
                const int a = p->getAlpha();
                if (a == 0) continue;
                const float r = p->getRed(), gg = p->getGreen(), b = p->getBlue();
                const float l = 0.2126f * r + 0.7152f * gg + 0.0722f * b;
                const auto c = [&] (float v) { return (juce::uint8) juce::jlimit (0, a, juce::roundToInt (l + (v - l) * amount)); };
                p->setARGB ((juce::uint8) a, c (r), c (gg), c (b));
            }
        }
    }
    juce::Image frame, small, tile;
};

// The VFD (Lilt's feel grid, S9): the OLED's pipeline set for a vacuum fluorescent display, its glow mint (S7, the
// palette's layerB): a stronger, tighter glow, no colour push, and the fine mesh a VFD shows in front of its segments.
// The content draws its own colours (lines, numbers, captions in mint; Lilt's dots keep early blue and late ochre).
struct VfdFx : OledFx
{
    VfdFx() { s = { 0.6f, 4.0f, 1.0f, 0.0f, 0.04f }; }
    static juce::Colour glow() { return juce::Colour (0xff84c7a8); }   // S7: mint, the palette's layerB
};

// ---- the surface layer (K36): one pass over the whole window, the same in every plug-in -------------------------
// The rendered parts are lit evenly so they can sit anywhere; this adds what one light across a real faceplate gives:
// a soft falloff (8 % lighter at the top left, 6 % darker at the bottom right) and a 1.2 % fine grain that the
// rendered parts and the live text share. Add it last, over everything; it takes no mouse clicks.
class SurfaceLayer : public juce::Component
{
public:
    SurfaceLayer() { setInterceptsMouseClicks (false, false); setOpaque (false); }

    void paint (juce::Graphics& g) override
    {
        const auto b = getLocalBounds().toFloat();
        {   // falloff along the diagonal: light over the top-left half, shade over the bottom-right half
            juce::ColourGradient light (juce::Colours::white.withAlpha (0.08f * 0.16f), b.getTopLeft(),
                                        juce::Colours::white.withAlpha (0.0f), b.getCentre(), false);
            g.setGradientFill (light); g.fillRect (b);
            juce::ColourGradient shade (juce::Colours::black.withAlpha (0.0f), b.getCentre(),
                                        juce::Colours::black.withAlpha (0.06f), b.getBottomRight(), false);
            g.setGradientFill (shade); g.fillRect (b);
        }
        g.setTiledImageFill (grain(), 0, 0, 1.0f);
        g.fillRect (b);
    }

private:
    // A 256 px tile of signed noise: white where the noise is above zero, black below, alphas set so that over the
    // plate (about 40/255) both directions move it by the same 1.2 % (3 levels) at one standard deviation.
    static const juce::Image& grain()
    {
        static const juce::Image tile = []
        {
            juce::Image img (juce::Image::ARGB, 256, 256, true);
            juce::Random r (7);
            for (int y = 0; y < 256; ++y)
                for (int x = 0; x < 256; ++x)
                {
                    const float n = (float) r.nextDouble() + (float) r.nextDouble() + (float) r.nextDouble() - 1.5f;   // ~normal, sd 0.5
                    const float levels = 3.0f * n / 0.5f;
                    img.setPixelAt (x, y, levels >= 0.0f ? juce::Colours::white.withAlpha (juce::jlimit (0.0f, 1.0f, levels / 215.0f))
                                                         : juce::Colours::black.withAlpha (juce::jlimit (0.0f, 1.0f, -levels / 40.0f)));
                }
            return img;
        }();
        return tile;
    }
};

// ---- type ---------------------------------------------------------------------------------------------------------
struct Type
{
    enum Face { Barlow, Condensed, Mono };

    // px = CSS font-size; trackingEm = CSS letter-spacing in em.
    static juce::Font font (Face face, int weight, float px, float trackingEm = 0.0f)
    {
        juce::Font f (juce::FontOptions().withTypeface (typeface (face, weight)).withPointHeight (px));
        if (trackingEm != 0.0f) f.setExtraKerningFactor (trackingEm * px / f.getHeight());
        return f;
    }
    static juce::Font barlow (float px, int weight = 500, float tracking = 0.0f) { return font (Barlow, weight, px, tracking); }
    static juce::Font condensed (float px, int weight = 600, float tracking = 0.16f) { return font (Condensed, weight, px, tracking); }
    static juce::Font mono (float px, int weight = 400) { return font (Mono, weight, px); }

    static juce::Typeface::Ptr typeface (Face face, int weight)
    {
        static Faces faces;
        const bool heavy = weight >= 550;
        switch (face)
        {
            case Barlow:    return heavy ? faces.barlow600 : faces.barlow500;
            case Condensed: return heavy ? faces.cond600 : faces.cond500;
            case Mono:      return heavy ? faces.mono500 : faces.mono400;
        }
        return faces.mono400;
    }

private:
    struct Faces
    {
        static juce::Typeface::Ptr load (const char* file)
        {
            int size = 0;
            const char* data = resource (file, size);
            return juce::Typeface::createSystemTypefaceFor (data, (size_t) size);
        }
        juce::Typeface::Ptr barlow500 = load ("barlow-latin-500-normal.ttf"), barlow600 = load ("barlow-latin-600-normal.ttf"),
                            cond500 = load ("barlow-condensed-latin-500-normal.ttf"), cond600 = load ("barlow-condensed-latin-600-normal.ttf"),
                            mono400 = load ("ibm-plex-mono-latin-400-normal.ttf"), mono500 = load ("ibm-plex-mono-latin-500-normal.ttf");
    };
};

inline float textWidth (const juce::Font& f, const juce::String& s) { return juce::GlyphArrangement::getStringWidth (f, s); }

// Text in a CSS-like box: x, the line box's top, a width; j's horizontal part is used.
inline void text (juce::Graphics& g, const juce::String& s, float x, float top, float w, const juce::Font& f,
                  juce::Justification j = juce::Justification::left)
{
    g.setFont (f);
    g.drawText (s, juce::Rectangle<float> (x, top, w, f.getHeight()), juce::Justification (j.getOnlyHorizontalFlags() | juce::Justification::verticallyCentred), false);
}

// Engraved: cut into the plate. Aluminium: a white 62 % line below, a black 12 % line above. Graphite (cut through the
// anodising): a black 75 % line above, a faint white line below. c: the letters' colour (default: the finish's engrave).
inline void engraved (juce::Graphics& g, const juce::String& s, float x, float top, float w, const juce::Font& f,
                      juce::Justification j = juce::Justification::left, juce::Colour c = {}, Finish finish = Finish::Aluminium)
{
    const auto& p = palette (finish);
    g.setColour (p.engraveBelow); text (g, s, x, top + 1.0f, w, f, j);
    g.setColour (p.engraveAbove); text (g, s, x, top - 1.0f, w, f, j);
    g.setColour (c.isTransparent() ? p.engrave : c); text (g, s, x, top, w, f, j);
}

// The fonts of the look.
inline juce::Font captionFont() { return Type::condensed (10.5f, 600, 0.16f); }   // group captions, spaced capitals
inline juce::Font labelFont (float px = 13.0f) { return Type::barlow (px, 500); }  // control names, sentence case
inline juce::Font valueFont (float px) { return Type::mono (px, 500); }           // values
inline juce::Font smallFont() { return Type::mono (9.5f); }                       // end labels, scale numbers

inline void caption (juce::Graphics& g, const juce::String& s, float x, float top, Finish finish = Finish::Aluminium)
{
    engraved (g, s.toUpperCase(), x, top, 300.0f, captionFont(), juce::Justification::left, {}, finish);
}

// ---- shapes -------------------------------------------------------------------------------------------------------
// A shadow inside r (CSS inset box-shadow): colour, blur, offset.
inline void insetShadow (juce::Graphics& g, juce::Rectangle<float> r, float radius, juce::Colour c, int blur, juce::Point<int> offset)
{
    juce::Path inside; inside.addRoundedRectangle (r, radius);
    juce::Path frame; frame.addRectangle (r.expanded ((float) blur * 2.0f + 8.0f));
    frame.addPath (inside);
    frame.setUsingNonZeroWinding (false);
    juce::Graphics::ScopedSaveState s (g);
    g.reduceClipRegion (inside);
    juce::DropShadow (c, blur, offset).drawForPath (g, frame);
}

// A recess in the plate: the plate's light edge below, a dark fill top to bottom, a shadow inside along the top.
inline void recess (juce::Graphics& g, juce::Rectangle<float> r, float radius, juce::Colour top, juce::Colour bottom,
                    juce::Colour shadow, int blur, int shadowY, float lightBelow = 0.7f)
{
    g.setColour (juce::Colours::white.withAlpha (lightBelow));
    g.fillRoundedRectangle (r.translated (0.0f, 1.0f), radius);
    g.setGradientFill (juce::ColourGradient (top, r.getX(), r.getY(), bottom, r.getX(), r.getBottom(), false));
    g.fillRoundedRectangle (r, radius);
    insetShadow (g, r, radius, shadow, blur, { 0, shadowY });
}

// The display well: smoked glass in a dark recess, a faint sheen across the top.
inline void displayWell (juce::Graphics& g, juce::Rectangle<float> r)
{
    g.setColour (juce::Colours::black.withAlpha (0.15f));
    g.fillRoundedRectangle (r.translated (0.0f, -1.0f), 4.0f);
    recess (g, r, 4.0f, juce::Colour (0xff1b1c1e), juce::Colour (0xff111214), juce::Colours::black.withAlpha (0.85f), 10, 3, 0.75f);
    g.setColour (juce::Colours::black.withAlpha (0.6f));
    g.drawRoundedRectangle (r.reduced (0.5f), 4.0f, 1.0f);
    juce::Graphics::ScopedSaveState s (g);
    juce::Path clip; clip.addRoundedRectangle (r, 4.0f);
    g.reduceClipRegion (clip);
    g.setGradientFill (juce::ColourGradient (juce::Colours::white.withAlpha (0.045f), r.getX(), r.getY(),
                                             juce::Colours::transparentWhite, r.getX(), r.getY() + 56.0f, false));
    g.fillRect (r.withHeight (56.0f));
}

// The status strip's recess.
inline void statusWell (juce::Graphics& g, juce::Rectangle<float> r)
{
    recess (g, r, 3.0f, juce::Colour (0xff141517), juce::Colour (0xff1c1d1f), juce::Colours::black.withAlpha (0.75f), 3, 2);
}

// The recessed track that keys and switches sit in.
inline void keyTrack (juce::Graphics& g, juce::Rectangle<float> r, Finish finish = Finish::Aluminium)
{
    recess (g, r, 4.0f, palette (finish).track, palette (finish).track, juce::Colours::black.withAlpha (0.5f), 3, 1);
}

// An engraved divider: a dark line with a light one to its right.
inline void seam (juce::Graphics& g, float x, float top, float height, Finish finish = Finish::Aluminium)
{
    g.setColour (palette (finish).seam);      g.fillRect (x, top, 1.0f, height);
    g.setColour (palette (finish).seamLight); g.fillRect (x + 1.0f, top, 1.0f, height);
}

// A 9 px screw head, lit from the top left, its slot at 35 degrees.
inline void screw (juce::Graphics& g, float x, float y)
{
    const auto r = juce::Rectangle<float> (x, y, 9.0f, 9.0f);
    g.setColour (juce::Colours::white.withAlpha (0.7f));
    g.fillEllipse (r.translated (0.0f, 1.0f));
    juce::ColourGradient head (juce::Colour (0xfff2f1ec), x + 3.15f, y + 2.7f, juce::Colour (0xff7c7b75), x + 3.15f + 8.6f, y + 2.7f, true);
    head.addColour (0.7, juce::Colour (0xffa9a8a2));
    g.setGradientFill (head);
    g.fillEllipse (r);
    g.setColour (juce::Colours::black.withAlpha (0.35f));
    g.drawEllipse (r.reduced (0.25f), 0.5f);
    juce::Path slot; slot.addRectangle (-3.0f, -0.5f, 6.0f, 1.0f);
    g.setColour (juce::Colour (0xff5a5954));
    g.fillPath (slot, juce::AffineTransform::rotation (juce::degreesToRadians (35.0f)).translated (x + 4.5f, y + 4.5f));
}

// The Aperture mark: the path from aperture.svg (210 x 176 units), read once and never redrawn by hand.
inline const juce::Path& aperturePath()
{
    static const juce::Path path = [] {
        int size = 0;
        const char* data = resource ("aperture.svg", size);
        juce::Path p;
        if (auto svg = juce::parseXML (juce::String::fromUTF8 (data, size)))
            if (auto* e = svg->getChildByName ("path"))
                p = juce::Drawable::parseSVGPath (e->getStringAttribute ("d"));
        return p;
    }();
    return path;
}

// The mark at (x, y), w wide, sunk into the plate: a light edge below, the mark in a dim grey.
inline void apertureMark (juce::Graphics& g, float x, float y, float w)
{
    const auto t = juce::AffineTransform::scale (w / 210.0f).translated (x, y);
    g.setColour (juce::Colours::white.withAlpha (0.7f)); g.fillPath (aperturePath(), t.translated (0.0f, 1.0f));
    g.setColour (juce::Colour (0xff7d7c76));             g.fillPath (aperturePath(), t);
}

// A tick ring round a knob (centre cx, cy): ticks 1.5 px wide from radius `outer` inward, majors longer.
inline void tickRing (juce::Graphics& g, float cx, float cy, float outer, int ticks, std::initializer_list<int> majors,
                      Finish finish = Finish::Aluminium)
{
    g.setColour (palette (finish).ticks);
    for (int i = 0; i < ticks; ++i)
    {
        const bool major = std::find (majors.begin(), majors.end(), i) != majors.end();
        juce::Path t; t.addRectangle (-0.75f, -outer, 1.5f, major ? 7.0f : 4.0f);
        g.fillPath (t, juce::AffineTransform::rotation (juce::degreesToRadians (-135.0f + 270.0f * (float) i / (float) (ticks - 1))).translated (cx, cy));
    }
}

// Shapes for the characters the font subsets don't have.
inline void dot (juce::Graphics& g, float cx, float cy, float d, juce::Colour c, bool hollow = false)
{
    g.setColour (c);
    const auto r = juce::Rectangle<float> (d, d).withCentre ({ cx, cy });
    if (hollow) g.drawEllipse (r.reduced (0.5f), 1.0f);
    else        g.fillEllipse (r);
}
inline void downTriangle (juce::Graphics& g, float cx, float cy, float w, juce::Colour c)
{
    juce::Path p; p.addTriangle (cx - w * 0.5f, cy - w * 0.3f, cx + w * 0.5f, cy - w * 0.3f, cx, cy + w * 0.4f);
    g.setColour (c);
    g.fillPath (p);
}

// A soft glow round a shape (CSS box-shadow 0 0 blur colour).
inline void glow (juce::Graphics& g, const juce::Path& shape, juce::Colour c, int blur)
{
    juce::DropShadow (c, blur, {}).drawForPath (g, shape);
}

// ---- the LookAndFeel ----------------------------------------------------------------------------------------------
class LeverLook : public juce::LookAndFeel_V4
{
public:
    static constexpr const char* kKnob = "lvrs.knob";
    static constexpr const char* kPointer = "lvrs.pointer";
    static constexpr const char* kBipolar = "lvrs.bipolar";
    static constexpr const char* kStyle = "lvrs.style";
    static constexpr const char* kTrimLeft = "lvrs.trimL";    // a key's left edge sits this far (0 or 0.5 px) inside its bounds
    static constexpr const char* kTrimRight = "lvrs.trimR";   // ... and its right edge (keys on half pixels)
    static constexpr float kSlotPad = 10.0f, kSlotTop = 12.0f, kSlotH = 6.0f;
    static constexpr int kSliderH = 34;

    explicit LeverLook (Finish f = Finish::Aluminium) : finish (f)
    {
        const auto& p = palette (f);
        setColour (juce::ComboBox::textColourId, p.accent);
        setColour (juce::PopupMenu::backgroundColourId, juce::Colour (0xff1a1b1d));
        setColour (juce::PopupMenu::textColourId, p.menuText);
        setColour (juce::PopupMenu::highlightedBackgroundColourId, juce::Colour (0xff2a2b2e));
        setColour (juce::PopupMenu::highlightedTextColourId, p.accent);
        setColour (juce::TooltipWindow::backgroundColourId, juce::Colour (0xff1d1e20));
        setColour (juce::TooltipWindow::textColourId, p.menuText);
        setColour (juce::TooltipWindow::outlineColourId, juce::Colours::black);
    }

    const Finish finish;

    static float ringRadius (int knob) { return (float) knob * 34.0f / 56.0f; }   // hover / drag / Spotlight ring
    static float bodySize (int knob) { return knob == 72 ? 100.0f : knob == 56 ? 78.0f : knob == 44 ? 61.0f : 50.0f; }   // 36 px: Graphite

    // ---- knobs: the body image (light from the top left, never turns) and a pointer drawn on top
    void drawRotarySlider (juce::Graphics& g, int x, int y, int w, int h, float pos, float startAngle, float endAngle, juce::Slider& s) override
    {
        const auto& p = palette (finish);
        const int knob = (int) s.getProperties().getWithDefault (kKnob, 56);
        const auto c = juce::Rectangle<float> ((float) x, (float) y, (float) w, (float) h).getCentre();
        const float body = bodySize (knob);
        auto bodyRect = juce::Rectangle<float> (body, body).withCentre (c);
        bodyRect.setPosition (std::floor (bodyRect.getX() + 0.5f), std::floor (bodyRect.getY() + 0.5f));   // whole px, as a browser places it
        drawImage (g, knobImage (knob), bodyRect);   // ImageCache keeps the decoded image

        const bool alu = finish == Finish::Aluminium;
        const float face = (float) knob * 0.80f;   // the cap (K29 two-tone: the graphite form on both finishes)
        const float angle = startAngle + pos * (endAngle - startAngle);
        const float pw = alu || knob >= 44 ? 2.5f : 2.0f;
        juce::Path ptr; ptr.addRoundedRectangle (-pw * 0.5f, -face * 0.5f + face * 0.08f, pw, face * 0.30f, pw * 0.5f);
        const auto rot = juce::AffineTransform::rotation (angle);
        if (alu)
        {   // a light edge below the pointer
            g.setColour (juce::Colours::white.withAlpha (0.55f));
            g.fillPath (ptr, juce::AffineTransform::translation (0.0f, 1.0f).followedBy (rot).translated (c.x, c.y));
        }
        else
        {   // graphite: a soft dark edge all round the pointer
            juce::Path placed (ptr);
            placed.applyTransform (rot.translated (c.x, c.y));
            glow (g, placed, juce::Colours::black.withAlpha (0.6f), 2);
        }
        const auto pc = s.getProperties().contains (kPointer) ? juce::Colour ((juce::uint32) (juce::int64) s.getProperties()[kPointer]) : p.pointer;
        g.setColour (pc);
        g.fillPath (ptr, rot.translated (c.x, c.y));

        const float rr = ringRadius (knob);
        if (s.isMouseButtonDown())
        {
            g.setColour (p.accent);
            g.drawEllipse (juce::Rectangle<float> (rr * 2.0f, rr * 2.0f).withCentre (c).reduced (0.75f), 1.5f);
        }
        else if (s.isMouseOver())
        {
            g.setColour (juce::Colours::black.withAlpha (0.3f));
            g.drawEllipse (juce::Rectangle<float> (rr * 2.0f, rr * 2.0f).withCentre (c).reduced (0.5f), 1.0f);
        }
    }

    // ---- linear slider: a machined slot, a tick rail under it, a machined thumb
    void drawLinearSlider (juce::Graphics& g, int x, int, int w, int, float sliderPos, float, float,
                           juce::Slider::SliderStyle style, juce::Slider& s) override
    {
        if (style != juce::Slider::LinearHorizontal) { LookAndFeel_V4::drawLinearSlider (g, x, 0, w, s.getHeight(), sliderPos, 0, 0, style, s); return; }
        const auto& p = palette (finish);
        const float top = kSlotTop, fx = (float) x, fw = (float) w;
        const bool alu = finish == Finish::Aluminium;
        if (alu) Kit::slot (g, { fx, top, fw, kSlotH });   // K23: cut through the plate
        else     recess (g, { fx, top, fw, kSlotH }, 3.0f, p.slot, p.slot, juce::Colours::black.withAlpha (0.8f), 2, 1);
        const bool bipolar = (bool) s.getProperties().getWithDefault (kBipolar, false);
        for (int i = 0; i <= 10; ++i)
        {
            const float tx = fx + 2.0f + (float) i * (fw - 4.0f) / 10.0f;
            if (bipolar && i == 5) { g.setColour (p.slotCentre); g.fillRect (tx - 0.5f, top + 9.0f, 2.0f, 10.0f); continue; }
            g.setColour (p.slotTick);
            g.fillRect (tx, top + 11.0f, 1.0f, (i == 0 || i == 10) ? 6.0f : 3.0f);
        }
        const auto thumb = thumbBounds (sliderPos);
        if (alu) Kit::thumb (g, thumb);   // K32: black, one grip line
        else     drawThumb (g, thumb);
        const auto ring = thumb.expanded (2.0f);
        if (s.isMouseButtonDown())
        {
            g.setColour (p.accent);
            g.drawRoundedRectangle (ring.expanded (0.75f), 4.75f, 1.5f);
        }
        else if (s.isMouseOver())
        {
            g.setColour (juce::Colours::black.withAlpha (0.3f));
            g.drawRoundedRectangle (ring.expanded (0.5f), 4.5f, 1.0f);
        }
    }

    static juce::Rectangle<float> thumbBounds (float sliderPos) { return { sliderPos - 8.0f, kSlotTop - 10.0f, 16.0f, 26.0f }; }

    static void drawThumb (juce::Graphics& g, juce::Rectangle<float> r)
    {
        juce::Path tp; tp.addRoundedRectangle (r, 3.0f);
        juce::DropShadow (juce::Colours::black.withAlpha (0.45f), 3, { 0, 2 }).drawForPath (g, tp);
        juce::ColourGradient v (juce::Colour (0xfff9f9f6), r.getX(), r.getY(), juce::Colour (0xffa9a8a2), r.getX(), r.getBottom(), false);
        v.addColour (0.4, juce::Colour (0xffe2e1dc));
        v.addColour (0.6, juce::Colour (0xffc4c3bd));
        g.setGradientFill (v);
        g.fillPath (tp);
        juce::Graphics::ScopedSaveState ss (g);
        g.reduceClipRegion (tp);
        g.setGradientFill (juce::ColourGradient (juce::Colours::black.withAlpha (0.14f), r.getX(), 0.0f, juce::Colours::transparentBlack, r.getX() + 3.0f, 0.0f, false));
        g.fillRect (r.withWidth (3.0f));
        g.setGradientFill (juce::ColourGradient (juce::Colours::transparentBlack, r.getRight() - 3.0f, 0.0f, juce::Colours::black.withAlpha (0.18f), r.getRight(), 0.0f, false));
        g.fillRect (r.withLeft (r.getRight() - 3.0f));
        g.setColour (juce::Colours::white);
        g.fillRect (r.getX(), r.getY() + 1.0f, r.getWidth(), 1.0f);
        g.setColour (juce::Colours::black.withAlpha (0.22f));
        g.drawRoundedRectangle (r.reduced (0.5f), 2.5f, 1.0f);
        g.setColour (juce::Colour (0xff6d6c66));
        g.fillRect (r.getX() + 7.5f, r.getY() + 5.0f, 1.0f, 16.0f);
        g.setColour (juce::Colours::white.withAlpha (0.8f));
        g.fillRect (r.getX() + 8.5f, r.getY() + 5.0f, 1.0f, 16.0f);
    }

    int getSliderThumbRadius (juce::Slider& s) override { return s.isHorizontal() ? 8 : LookAndFeel_V4::getSliderThumbRadius (s); }

    juce::Slider::SliderLayout getSliderLayout (juce::Slider& s) override
    {
        juce::Slider::SliderLayout l;
        l.sliderBounds = s.getLocalBounds();
        if (s.isHorizontal()) l.sliderBounds.reduce ((int) kSlotPad, 0);   // the thumb's centre travels the slot's full length
        return l;
    }

    // ---- keys and switches
    static juce::Rectangle<float> keyRect (juce::Button& b)
    {
        auto r = b.getLocalBounds().toFloat();
        r.removeFromLeft ((float) b.getProperties().getWithDefault (kTrimLeft, 0.0f));
        r.removeFromRight ((float) b.getProperties().getWithDefault (kTrimRight, 0.0f));
        return r;
    }

    void drawButtonBackground (juce::Graphics& g, juce::Button& b, const juce::Colour&, bool over, bool down) override
    {
        const auto r = keyRect (b);
        const bool segment = b.getProperties().getWithDefault (kStyle, "key").toString() == "segment";
        const bool on = b.getToggleState();
        const float radius = segment ? 3.0f : 2.0f;
        juce::Path shape; shape.addRoundedRectangle (r, radius);
        if (finish == Finish::Aluminium)
        {   // the kit (Kit::key, Kit::track / slider) is drawn by the editor beneath, as its shadow reaches past the button
            if (over && ! down && ! on) { g.setColour (juce::Colours::white.withAlpha (segment ? 0.06f : 0.05f)); g.fillPath (shape); }
            return;
        }
        if (segment && ! on)
        {
            if (down)      { g.setColour (juce::Colours::black.withAlpha (0.08f)); g.fillPath (shape); }
            else if (over) { g.setColour (juce::Colours::white.withAlpha (0.18f)); g.fillPath (shape); }
            return;
        }
        if (on && ! segment)
        {
            g.setGradientFill (juce::ColourGradient (juce::Colour (0xff1d1e20), 0.0f, r.getY(), juce::Colour (0xff2a2b2e), 0.0f, r.getBottom(), false));
            g.fillPath (shape);
            insetShadow (g, r, radius, juce::Colours::black.withAlpha (0.8f), 2, { 0, 1 });
            return;
        }
        if (down && ! segment)
        {
            g.setGradientFill (juce::ColourGradient (juce::Colour (0xffc4c3bd), 0.0f, r.getY(), juce::Colour (0xffdcdbd6), 0.0f, r.getBottom(), false));
            g.fillPath (shape);
            insetShadow (g, r, radius, juce::Colours::black.withAlpha (0.45f), 2, { 0, 1 });
            return;
        }
        const bool hover = over && ! segment;
        juce::DropShadow (juce::Colours::black.withAlpha (segment ? 0.4f : 0.35f), segment ? 2 : 1, { 0, 1 }).drawForPath (g, shape);
        g.setGradientFill (juce::ColourGradient (hover ? juce::Colours::white : juce::Colour (0xfffafaf8), 0.0f, r.getY(),
                                                 hover ? juce::Colour (0xffd9d8d2) : juce::Colour (0xffcfcec8), 0.0f, r.getBottom(), false));
        g.fillPath (shape);
        {
            juce::Graphics::ScopedSaveState ss (g);
            g.reduceClipRegion (shape);
            g.setColour (juce::Colours::white);
            g.fillRect (r.getX(), r.getY(), r.getWidth(), 1.0f);
        }
        if (hover) { g.setColour (juce::Colours::black.withAlpha (0.25f)); g.drawRoundedRectangle (r.reduced (0.5f), radius, 1.0f); }
    }

    juce::Font getTextButtonFont (juce::TextButton& b, int) override
    {
        return Type::mono (b.getProperties().getWithDefault (kStyle, "key").toString() == "segment" ? 11.5f : 11.0f);
    }

    void drawButtonText (juce::Graphics& g, juce::TextButton& b, bool over, bool down) override
    {
        const auto& p = palette (finish);
        const bool segment = b.getProperties().getWithDefault (kStyle, "key").toString() == "segment";
        const bool on = b.getToggleState();
        const auto f = getTextButtonFont (b, b.getHeight());
        const auto r = keyRect (b);
        const float top = r.getCentreY() - f.getHeight() * 0.5f;
        if (finish == Finish::Aluminium)
        {   // black keys and a black channel: pale words, ochre on the chosen key; on the switch the chosen segment's word
            // bright, the other dim (the raised slider reads mid grey, so dark words were lost on it)
            g.setColour (segment ? (on ? juce::Colour (0xfff2f2ee) : juce::Colour (0xff6f747b)) : on ? p.accent : (over && ! down) ? juce::Colour (0xffe4e6ea) : juce::Colour (0xffc9ccd1));
            text (g, b.getButtonText(), r.getX(), top, r.getWidth(), f, juce::Justification::centred);
            return;
        }
        if (segment && ! on)
        {
            g.setColour (juce::Colours::white.withAlpha (0.4f));
            text (g, b.getButtonText(), r.getX(), top + 1.0f, r.getWidth(), f, juce::Justification::centred);
        }
        g.setColour (segment ? (on ? p.value : juce::Colour (0xff4f4e49))
                             : on ? p.accent : (over && ! down) ? p.value : juce::Colour (0xff3b3a36));
        text (g, b.getButtonText(), r.getX(), top, r.getWidth(), f, juce::Justification::centred);
    }

    // ---- the display window (a ComboBox) and its menu
    void drawComboBox (juce::Graphics& g, int w, int h, bool, int, int, int, int, juce::ComboBox& box) override
    {
        const auto r = juce::Rectangle<float> ((float) w, (float) h);
        if (finish != Finish::Aluminium)   // aluminium: the kit's window (Kit::display) is drawn by the editor beneath
            recess (g, r, 3.0f, juce::Colour (0xff151617), juce::Colour (0xff1d1e20), juce::Colours::black.withAlpha (0.8f), 4, 2);
        if (box.isPopupActive())
        {
            g.setColour (palette (finish).accent.withAlpha (0.55f));
            g.drawRoundedRectangle (r.reduced (0.5f), 3.0f, 1.0f);
        }
        juce::Path chevron;
        chevron.startNewSubPath (0.9f, 1.0f); chevron.lineTo (4.5f, 5.0f); chevron.lineTo (8.1f, 1.0f);
        g.setColour (juce::Colour (0xff7c7f85));
        g.strokePath (chevron, juce::PathStrokeType (1.4f), juce::AffineTransform::translation ((float) w - 19.0f, 11.0f));
    }

    juce::Font getComboBoxFont (juce::ComboBox&) override { return Type::mono (12.5f); }

    void positionComboBoxText (juce::ComboBox& box, juce::Label& label) override
    {
        label.setBounds (11, 0, box.getWidth() - 30, box.getHeight());
        label.setBorderSize ({});
        label.setFont (getComboBoxFont (box));
    }

    juce::Font getPopupMenuFont() override { return Type::mono (11.5f); }
    int getPopupMenuBorderSize() override { return 1; }

    void drawPopupMenuBackground (juce::Graphics& g, int w, int h) override
    {
        g.fillAll (findColour (juce::PopupMenu::backgroundColourId));
        g.setColour (juce::Colours::black);
        g.drawRect (0, 0, w, h);
    }

    void getIdealPopupMenuItemSize (const juce::String& t, bool separator, int, int& w, int& h) override
    {
        w = (int) std::ceil (textWidth (getPopupMenuFont(), t)) + 30;
        h = separator ? 7 : 24;
    }

    // The current item (ticked) is lit in the accent; the one under the mouse is lifted.
    void drawPopupMenuItem (juce::Graphics& g, const juce::Rectangle<int>& area, bool separator, bool, bool highlighted, bool ticked,
                            bool, const juce::String& t, const juce::String&, const juce::Drawable*, const juce::Colour*) override
    {
        if (separator) { g.setColour (juce::Colour (0xff2a2b2e)); g.fillRect (area.withSizeKeepingCentre (area.getWidth(), 1)); return; }
        const auto r = area.toFloat();
        if (ticked || highlighted)
        {
            g.setColour (ticked ? juce::Colour (0xff2a2b2e) : juce::Colour (0xff232427));
            g.fillRect (r);
        }
        g.setColour (ticked ? palette (finish).accent : highlighted ? palette (finish).straight : palette (finish).menuText);
        const auto f = getPopupMenuFont();
        text (g, t, r.getX() + 11.0f, r.getCentreY() - f.getHeight() * 0.5f, r.getWidth() - 14.0f, f);
    }

    // ---- tooltips
    juce::Rectangle<int> getTooltipBounds (const juce::String& tip, juce::Point<int> at, juce::Rectangle<int> parent) override
    {
        const int w = (int) std::ceil (textWidth (Type::mono (10.5f), tip)) + 20, h = 22;
        return juce::Rectangle<int> (at.x - w / 2, at.y + 14, w, h).constrainedWithin (parent);
    }

    void drawTooltip (juce::Graphics& g, const juce::String& tip, int w, int h) override
    {
        const auto r = juce::Rectangle<float> ((float) w, (float) h);
        g.setColour (juce::Colour (0xff1d1e20));
        g.fillRoundedRectangle (r, 3.0f);
        g.setColour (juce::Colours::black);
        g.drawRoundedRectangle (r.reduced (0.5f), 3.0f, 1.0f);
        g.setColour (palette (finish).menuText);
        const auto f = Type::mono (10.5f);
        text (g, tip, 0.0f, r.getCentreY() - f.getHeight() * 0.5f, r.getWidth(), f, juce::Justification::centred);
    }

    // ---- Spotlight: a 2 px ochre ring with a soft glow; the tag a dark pill with ochre text
    template <typename SpotlightStyle>
    static void styleSpotlight (SpotlightStyle& st, Finish f = Finish::Aluminium)
    {
        const auto& p = palette (f);
        st.glow = p.accent;
        st.tagBack = juce::Colour (0xff1d1e20);
        st.tagText = p.accent;
        st.tagFont = Type::mono (10.5f);
        st.separator = ": ";
        st.tagOutline = false;
        st.tagHeight = 20.0f;
        st.tagPadding = 20.0f;
        st.paintGlow = [f] (juce::Graphics& g, juce::Component& target, juce::Rectangle<float> area, float a) { spotlightGlow (g, target, area, a, f); };
    }

    static void spotlightGlow (juce::Graphics& g, juce::Component& target, juce::Rectangle<float> area, float a, Finish f = Finish::Aluminium)
    {
        const auto accent = palette (f).accent;
        juce::Path ring;
        if (auto* s = dynamic_cast<juce::Slider*> (&target); s != nullptr && s->isRotary())
        {
            const float rr = ringRadius ((int) s->getProperties().getWithDefault (kKnob, 56));
            ring.addEllipse (juce::Rectangle<float> (rr * 2.0f, rr * 2.0f).withCentre (area.getCentre()));
        }
        else if (s != nullptr && s->isHorizontal())
        {
            const auto thumb = thumbBounds ((float) s->getPositionOfValue (s->getValue())).expanded (2.0f).translated (area.getX(), area.getY());
            ring.addRoundedRectangle (thumb, 4.0f);
        }
        else
            ring.addRoundedRectangle (area.expanded (2.0f), 4.0f);
        {   // the glow only outside the ring, as a CSS box-shadow: the control itself stays clear
            juce::Graphics::ScopedSaveState ss (g);
            juce::Path outside; outside.addRectangle (ring.getBounds().expanded (40.0f));
            outside.addPath (ring);
            outside.setUsingNonZeroWinding (false);
            g.reduceClipRegion (outside);
            glow (g, ring, accent.withAlpha (0.6f * a), 12);
        }
        g.setColour (accent.withAlpha (a));
        g.strokePath (ring, juce::PathStrokeType (2.0f));
    }

private:
    // The knob bodies of this finish (loaded on first use, so a plug-in carries only its own finish's images).
    juce::Image knobImage (int knob) const
    {
        const juce::String name = juce::String (finish == Finish::Aluminium ? "knob-" : "gknob-") + juce::String (knob) + "@2x.png";
        return image (name.toRawUTF8());
    }
};
} // namespace lvrs
