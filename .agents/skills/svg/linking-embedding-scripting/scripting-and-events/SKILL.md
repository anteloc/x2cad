---
name: scripting-and-events
description: 'SVG scripting and interactivity: the script element, event attributes (onclick, onload, onfocus...), supported events (load, error, unload, beginEvent...), pointer-events and hit testing, event processing order, the focus model and tabindex. Use when making SVG interactive, determining which element receives pointer input, or reviewing script handling.'
---

# Scripting, Events, Pointer Interaction and Focus

How SVG becomes interactive: the events it supports, event attributes, the ‘script’ element, pointer-event targeting and the `pointer-events` property, hit testing, event processing order, and the focus model. Use it to decide which element receives a click, to implement or review hit testing, or to handle scripts and event attributes. Hyperlinks are in [linking](../linking/SKILL.md); animation overview is in [document-structure](../../document-structure/SKILL.md).

## Supported events

SVG's DOM is compatible with all event types and interfaces from **UI Events** and the **Clipboard API and events**. All SVG-namespace elements accept the matching event attributes, and the IDL properties come from `GlobalEventHandlers` on `SVGElement`. Conforming software must support all non-deprecated event types that could occur in its use; software without user interaction should still support events that fire without it (`load`, `error`). SVG 1.1 events such as `SVGLoad` and `SVGError` were replaced by the unprefixed `load` and `error`.

| Event | Attribute | Notes |
|---|---|---|
| `load` | `onload` | dispatched only to **structurally external elements** and to the Window, when their external resources finish loading. On ‘svg’ it fires only when all document resources are loaded. Does not bubble, not cancelable. Mutually exclusive with `error` for a given element. |
| `unload` | `onunload` | outermost ‘svg’ only; when the DOM implementation removes the document from a window or frame. Does not bubble, not cancelable. |
| `error` | `onerror` | a structurally external element failed to load, or a script error. Bubbles, not cancelable. |
| `beginEvent`, `endEvent`, `repeatEvent` (animation elements) | `onbegin`, `onend`, `onrepeat` | state changes of animation elements (SMIL TimeEvent); the attributes have no effect on other elements; not animatable; only fire for "bubbling" and "at target" phases |

For animation `begin`/`end` event-value timing, use the first-column names for these events and the UI event type name for others; for DOM listeners use the UI Event name. Event-value times resolve only in response to bubbling or at-target events. Bubble/cancelable requirements apply to UA-dispatched events only.

## Event attributes

- Name = `on` + event name; available on all SVG elements for every supported event type; same requirements as HTML event handler content attributes; **not animatable**.
- Content is ECMAScript (`application/ecmascript`). It becomes the body of a listener function that receives the event object as **`evt`** (e.g. `onclick="MyClickHandler(evt)"`).
- Equivalent to registering an `EventListener` for the bubbling and at-target phases only (as if `useCapture` were false); changing the attribute replaces the listener; order relative to other listeners is unspecified.

## The ‘script’ element

Never-rendered, structurally external element (UA stylesheet `display: none`, important). Equivalent to HTML `script`; functions defined in any ‘script’ are global to the current document. Content: character data.

| Attribute | Value | Initial | Notes |
|---|---|---|---|
| ‘href’ | URL | none | external script resource (fetched per [linking](../linking/SKILL.md)); deprecated `xlink:href`; not animatable |
| ‘type’ | media type | `application/ecmascript` | if the UA does not support the language, the script is **not executed** |
| ‘crossorigin’ | `anonymous` \| `use-credentials` | per HTML | CORS settings attribute; animatable |

Scripts in a use-element shadow tree are inert ([document-structure](../../document-structure/SKILL.md)); scripts do not run in secure modes ([conformance](../../reference/conformance/SKILL.md)). DOM `SVGScriptElement` has `type`, `crossOrigin` (and `href` via the URL-reference mixin).

## Pointer events and the target element

- A pointer event's **target** is the topmost **graphics** element whose relevant graphical content (per `pointer-events`) is under the pointer. Elements that are not displayed (`display: none` on them or an ancestor) cannot be targets. No target means the event is ignored (and may trigger UA window behavior such as a context menu).
- Dispatch follows normal event flow; for shadow trees (‘use’) it follows DOM dispatching with retargeting ([document-structure](../../document-structure/SKILL.md)).
- The ‘svg’ element is not a graphics element: the outermost ‘svg’ of a stand-alone file is never a target (events can still bubble to it). Behavior for embedded SVG images is implementation-specific.
- **Hit testing** depends on pointer position, element geometry and the computed `pointer-events`. Clipping is a binary boundary: pointer events are captured normally over rendered areas and **not** over clipped-away areas. A **mask** does not block hits: pointer events are still captured where the mask is fully transparent. `filter` has **no effect** on pointer events. `opacity`, `fill-opacity`, `stroke-opacity`, `fill` and `stroke` values do not affect it (beyond the `none` checks below).

### Processing order for a target element (after DOM dispatch)

1. If a handler called `preventDefault()`, stop processing for this element.
2. Show ‘title’/description info if supported (tooltip, status bar).
3. Apply matching dynamic pseudo-classes (`:hover`, `:active`, `:focus`).
4. Resolve event-based animation timing instances and perform consequences (start/stop).
5. If it is a hyperlink (inside an ‘a’) and the event activates it, and traversal changes context, stop.
6. For a text content element and a selection-type event (drag, double-click), run text selection.
7. For events that invoke special UI (right-click, command-click), invoke UA behavior such as a context menu.

## The `pointer-events` property

`auto | bounding-box | visiblePainted | visibleFill | visibleStroke | visible | painted | fill | stroke | all | none`; initial `auto` (same as `visiblePainted`); inherited; applies to container elements, graphics elements and ‘use’; discrete. It controls UI events (clicks), dynamic pseudo-classes and hyperlinks.

| Value | Target when pointer is over... | `visibility` must be `visible`? |
|---|---|---|
| `auto` / `visiblePainted` | fill area with `fill` ≠ `none`, or stroke area with `stroke` ≠ `none` | yes |
| `visibleFill` | fill area (value of `fill` ignored) | yes |
| `visibleStroke` | stroke area (value of `stroke` ignored) | yes |
| `visible` | fill or stroke area | yes |
| `painted` | painted fill or stroke area (`fill`/`stroke` ≠ `none`) | no |
| `fill` | fill area | no |
| `stroke` | stroke area | no |
| `all` | fill or stroke area | no |
| `bounding-box` | the element's bounding box | n/a |
| `none` | never | n/a |

- **Text:** hit-testing is per **character cell**. `visiblePainted` needs fill or stroke ≠ `none` plus `visibility: visible`; `visibleFill`/`visibleStroke`/`visible` are equivalent (anywhere in the cell if visible); `painted` needs fill or stroke ≠ `none`; `fill`/`stroke`/`all` are equivalent (anywhere in the cell); `none` never.
- **Raster images:** whole-image rectangle. `visiblePainted`/`visible*` values require `visibility: visible`; `painted`, `fill`, `stroke`, `all` do not; `none` never.
- **‘foreignObject’:** the rectangular object bounding box (as for raster images); UAs may also allow its foreign content to be hit-tested.

## Focus

- Same model as HTML: at most one focused element per document; it matches `:focus` and receives keyboard events. Interactive UAs must visibly indicate focus when it changes through keyboard/non-pointer input (usually an outline) and may always indicate it; authors may restyle with `:focus` but should not remove the indication.
- Focusable (tabindex focus flag set) in interactive documents: the document root element; any element generating a scrollable region (e.g. in ‘foreignObject’); any directly rendered element with a valid integer ‘tabindex’; all ‘a’ elements that are valid links (unless the UA offers its own link traversal). Instances in a use-element shadow tree are focusable too. SVG Tiny 1.2 `focusable="true"` should be honored for compatibility (new content: omit it, or pair it with `tabindex="0"`). UAs may treat other elements as focusable; authors should not rely on it.
- Sequential order follows HTML `tabindex` rules; use-shadow content is inserted as if children of the ‘use’. Mixed HTML/inline-SVG documents share **one** combined focus order.
- A **non-rendered** element can never receive focus; a programmatic focus call is aborted. Moving focus outside the viewport should scroll or pan it into view. Focusable elements without activation behavior fire `click` on non-mouse activation (Enter). SVG has no `accesskey`.

## Source docs

Verbatim copies, for details not covered above:

- [interact.md](references/interact.md)
