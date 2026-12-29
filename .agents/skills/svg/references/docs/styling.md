<!-- Generated contents. Numbers are lines in this file. -->
- 17: 6.1. Styling SVG content using CSS[](#StylingUsingCSS)
- 25: 6.2. Inline style sheets: the ‘style’ element[](#StyleElement)
- 78: 6.3. External style sheets: the effect of the HTML ‘link’ element[](#LinkElement)
- 102: 6.4. Style sheets in HTML documents[](#StyleSheetsInHTMLDocuments)
- 106: 6.5. Element-specific styling: the ‘class’ and ‘style’ attributes[](#ElementSpecificStyling)
- 152: 6.6. Presentation attributes[](#PresentationAttributes)
- 229: 6.7. Required properties[](#RequiredProperties)
- 248: 6.8. User agent style sheet[](#UAStyleSheet)
- 295: 6.9. Required CSS features[](#RequiredCSSFeatures)
- 305: 6.10. DOM interfaces[](#DOMInterfaces)
  - 307: 6.10.1. Interface SVGStyleElement[](#InterfaceSVGStyleElement)
<!-- Source starts below. -->

# Chapter 6: Styling

## 6.1. Styling SVG content using CSS[](#StylingUsingCSS)

Elements in an SVG document can be styled using CSS. Most visual characteristics and some aspects of element geometry are controlled using CSS <span class="dfn">properties</span>. For example, the [fill](painting.md#FillProperty) property controls the paint used to fill the inside of a shape, and the [width](geometry.md#Sizing) and [height](geometry.md#Sizing) properties are used to control the size of a ‘[rect](shapes.md#RectElement)’ element.

SVG user agents must support all of the CSS styling mechanisms described in this chapter.

In SVG 1.1, support for inline style sheets using the ‘[style](#StyleElement)’ element and ‘[style](#StyleAttribute)’ was not required. In SVG 2, these are required.

## 6.2. Inline style sheets: the ‘style’ element[](#StyleElement)

|  |  |
|----|----|
| SVG 2 Requirement: | Add HTML5 ‘style’ element attributes to SVG's ‘[style](#StyleElement)’ element. |
| Resolution: | [SVG 2 ‘style’ element shall be aligned with the HTML5 ‘style’ element.](https://www.w3.org/2011/10/28-svg-irc#T18-45-45) |
| Purpose: | To not surprise authors with different behavior for the ‘style’ element in HTML and SVG content. |
| Owner: | Cameron ([ACTION-3277](https://www.w3.org/Graphics/SVG/WG/track/actions/3277)) |

The ‘[style](#StyleElement)’ element allows style sheets to be embedded directly within SVG content. SVG's ‘[style](#StyleElement)’ element has the same attributes as the [corresponding element in HTML](https://html.spec.whatwg.org/multipage/semantics.html#the-style-element).

‘<span class="dfn">style</span>’

Categories:  
[Never-rendered element](render.md#TermNeverRenderedElement)

Content model:  
Character data.

Attributes:  
- [core attributes](struct.md#TermCoreAttribute) — ‘[id](struct.md#IDAttribute)’, ‘[tabindex](struct.md#SVGElementTabindexAttribute)’, ‘[autofocus](struct.md#SVGElementAutofocusAttribute)’, ‘[lang](struct.md#LangAttribute)’, ‘[xml:space](struct.md#XMLSpaceAttribute)’, ‘[class](#ClassAttribute)’, ‘[style](#StyleAttribute)’
- [global event attributes](https://html.spec.whatwg.org/multipage/webappapis.html#globaleventhandlers) — ‘[oncancel](interact.md#EventAttributes)’, ‘[oncanplay](interact.md#EventAttributes)’, ‘[oncanplaythrough](interact.md#EventAttributes)’, ‘[onchange](interact.md#EventAttributes)’, ‘[onclick](interact.md#EventAttributes)’, ‘[onclose](interact.md#EventAttributes)’, ‘[oncopy](interact.md#EventAttributes)’, ‘[oncuechange](interact.md#EventAttributes)’, ‘[oncut](interact.md#EventAttributes)’, ‘[ondblclick](interact.md#EventAttributes)’, ‘[ondrag](interact.md#EventAttributes)’, ‘[ondragend](interact.md#EventAttributes)’, ‘[ondragenter](interact.md#EventAttributes)’, ‘[ondragexit](interact.md#EventAttributes)’, ‘[ondragleave](interact.md#EventAttributes)’, ‘[ondragover](interact.md#EventAttributes)’, ‘[ondragstart](interact.md#EventAttributes)’, ‘[ondrop](interact.md#EventAttributes)’, ‘[ondurationchange](interact.md#EventAttributes)’, ‘[onemptied](interact.md#EventAttributes)’, ‘[onended](interact.md#EventAttributes)’, ‘[onerror](interact.md#EventAttributes)’, ‘[onfocus](interact.md#EventAttributes)’, ‘[oninput](interact.md#EventAttributes)’, ‘[oninvalid](interact.md#EventAttributes)’, ‘[onkeydown](interact.md#EventAttributes)’, ‘[onkeypress](interact.md#EventAttributes)’, ‘[onkeyup](interact.md#EventAttributes)’, ‘[onload](interact.md#EventAttributes)’, ‘[onloadeddata](interact.md#EventAttributes)’, ‘[onloadedmetadata](interact.md#EventAttributes)’, ‘[onloadstart](interact.md#EventAttributes)’, ‘[onmousedown](interact.md#EventAttributes)’, ‘[onmouseenter](interact.md#EventAttributes)’, ‘[onmouseleave](interact.md#EventAttributes)’, ‘[onmousemove](interact.md#EventAttributes)’, ‘[onmouseout](interact.md#EventAttributes)’, ‘[onmouseover](interact.md#EventAttributes)’, ‘[onmouseup](interact.md#EventAttributes)’, ‘[onpaste](interact.md#EventAttributes)’, ‘[onpause](interact.md#EventAttributes)’, ‘[onplay](interact.md#EventAttributes)’, ‘[onplaying](interact.md#EventAttributes)’, ‘[onprogress](interact.md#EventAttributes)’, ‘[onratechange](interact.md#EventAttributes)’, ‘[onreset](interact.md#EventAttributes)’, ‘[onresize](interact.md#EventAttributes)’, ‘[onscroll](interact.md#EventAttributes)’, ‘[onseeked](interact.md#EventAttributes)’, ‘[onseeking](interact.md#EventAttributes)’, ‘[onselect](interact.md#EventAttributes)’, ‘[onshow](interact.md#EventAttributes)’, ‘[onstalled](interact.md#EventAttributes)’, ‘[onsubmit](interact.md#EventAttributes)’, ‘[onsuspend](interact.md#EventAttributes)’, ‘[ontimeupdate](interact.md#EventAttributes)’, ‘[ontoggle](interact.md#EventAttributes)’, ‘[onvolumechange](interact.md#EventAttributes)’, ‘[onwaiting](interact.md#EventAttributes)’, ‘[onwheel](interact.md#EventAttributes)’
- ‘[type](#StyleElementTypeAttribute)’
- ‘[media](#StyleElementMediaAttribute)’
- ‘[title](#StyleElementTitleAttribute)’

DOM Interfaces:  
- [SVGStyleElement](#InterfaceSVGStyleElement)

*Attribute definitions:*

| Name                          | Value       | Initial value | Animatable |
|-------------------------------|-------------|---------------|------------|
| <span class="dfn">type</span> | (see below) | (none)        | no         |

This attribute specifies the style sheet language of the element's contents, as a [media type](https://www.ietf.org/rfc/rfc2046.txt). \[[rfc2046](refs.md#ref-rfc2046)\]. If the attribute is not specified, then the style sheet language is assumed to be CSS. This attribute is obsolete and should not be used.

| Name                           | Value       | Initial value | Animatable |
|--------------------------------|-------------|---------------|------------|
| <span class="dfn">media</span> | (see below) | (none)        | no         |

This attribute specifies a media query that must be matched for the style sheet to apply. Its value is parsed as a [media_query_list](https://www.w3.org/TR/css3-mediaqueries/#syntax). If not specified, the style sheet applies unconditionally.

| Name                           | Value       | Initial value | Animatable |
|--------------------------------|-------------|---------------|------------|
| <span class="dfn">title</span> | (see below) | (none)        | no         |

This attribute specifies a title for the style sheet, which is used when exposing and selecting between alternate style sheets. The attribute takes any value.

The semantics and processing of a ‘[style](#StyleElement)’ and its attributes must be the same as is defined for the [HTML ‘style’ element](https://html.spec.whatwg.org/multipage/semantics.html#the-style-element).

The style sheet's text content is never directly rendered; the [display](render.md#VisibilityControl) value for the ‘[style](#StyleElement)’ element must always be set to none by the [user agent style sheet](#UAStyleSheet), and this declaration must have importance over any other CSS rule or presentation attribute.

## 6.3. External style sheets: the effect of the HTML ‘link’ element[](#LinkElement)

An [HTML ‘link’ element](https://html.spec.whatwg.org/multipage/semantics.html#the-link-element) in an SVG document (that is, an element in the HTML namespace with local name "link") with its ‘rel’ attribute set to 'stylesheet' must be processed as defined in the HTML specification and cause external style sheets to be loaded and applied to the document. Such elements in HTML documents outside of an inline SVG fragment must also apply to the SVG content.

Because the element is required to be in the HTML namespace, it is not possible for an [HTML ‘link’ element](https://html.spec.whatwg.org/multipage/semantics.html#the-link-element) to be parsed as part of an inline SVG fragment in a text/html document. However, when parsing an SVG document using XML syntax, XML namespace declarations can be used to place the element in the HTML namespace.

Note that an alternative way to reference external style sheets without using the [HTML ‘link’ element](https://html.spec.whatwg.org/multipage/semantics.html#the-link-element) is to use an @import rule in an inline style sheet. For example:

    <svg xmlns="http://www.w3.org/2000/svg">
      <style>
        @import url(mystyles.css);
      </style>
      <rect .../>
    </svg>

would behave similarly to:

    <svg xmlns="http://www.w3.org/2000/svg">
      <link xmlns="http://www.w3.org/1999/xhtml" rel="stylesheet" href="mystyles.css" type="text/css"/>
      <rect .../>
    </svg>

Or, in XML documents, external CSS style sheets may be included using the [\<?xml-stylesheet?\>](https://www.w3.org/TR/xml-stylesheet) processing instruction \[[xml-stylesheet](refs.md#ref-xml-stylesheet)\].

## 6.4. Style sheets in HTML documents[](#StyleSheetsInHTMLDocuments)

When an SVG ‘[style](#StyleElement)’ or an HTML ‘style’ element is used in an HTML document, those style sheets must apply to all HTML and inline SVG content in the document. Similarly, any HTML ‘style’ element used in an SVG document must also apply its style sheet to the document.

## 6.5. Element-specific styling: the ‘class’ and ‘style’ attributes[](#ElementSpecificStyling)

As with HTML, SVG supports the ‘[class](#ClassAttribute)’ and ‘[style](#StyleAttribute)’ attributes on all elements to support element-specific styling.

*Attribute definitions:*

| Name | Value | Initial value | Animatable |
|----|----|----|----|
| <span class="dfn">class</span> | [set of space-separated tokens](https://html.spec.whatwg.org/multipage/common-microsyntaxes.html#set-of-space-separated-tokens) \[HTML\] | (none) | yes |

The ‘[class](#ClassAttribute)’ attribute assigns one or more class names to an element, which can then be used for addressing by the styling language.

| Name                           | Value       | Initial value | Animatable |
|--------------------------------|-------------|---------------|------------|
| <span class="dfn">style</span> | (see below) | (none)        | no         |

The ‘[style](#StyleAttribute)’ attribute is used to supply a CSS declaration of an element. The attribute is [parsed as a declaration-list](https://www.w3.org/TR/2013/REC-css-style-attr-20131107/#syntax).

Aside from the way that the ‘[class](#ClassAttribute)’ attribute is reflected in the SVG DOM (in the [className](types.md#__svg__SVGElement__className) IDL attribute on [SVGElement](types.md#InterfaceSVGElement)), the semantics and behavior of the ‘[class](#ClassAttribute)’ and ‘[style](#StyleAttribute)’ attributes must be the same as that for [the corresponding attributes in HTML](https://html.spec.whatwg.org/multipage/dom.html#global-attributes).

In the following example, the ‘[text](text.md#TextElement)’ element is used in conjunction with the ‘[class](#ClassAttribute)’ attribute to markup document messages. Messages appear in both English and French versions.


    <!-- English messages -->
    <text class="info" lang="en">Variable declared twice</text>
    <text class="warning" lang="en">Undeclared variable</text>
    <text class="error" lang="en">Bad syntax for variable name</text>
    <!-- French messages -->
    <text class="info" lang="fr">Variable déclarée deux fois</text>
    <text class="warning" lang="fr">Variable indéfinie</text>
    <text class="error" lang="fr">Erreur de syntaxe pour variable</text>

The following CSS style rules would tell visual user agents to display informational messages in green, warning messages in yellow, and error messages in red:


    text.info    { fill: green; }
    text.warning { fill: yellow; }
    text.error   { fill: red; }

This example shows how the ‘[style](#StyleAttribute)’ attribute can be used to style ‘[text](text.md#TextElement)’ elements similarly to the previous example:


    <text style="fill: green;" lang="en">Variable declared twice</text>
    <text style="fill: yellow;" lang="en">Undeclared variable</text>
    <text style="fill: red;" lang="en">Bad syntax for variable name</text>

## 6.6. Presentation attributes[](#PresentationAttributes)

Some styling properties can be specified not only in style sheets and ‘[style](#StyleAttribute)’ attributes, but also in <span class="dfn">presentation attributes</span>. These are attributes whose name matches (or is similar to) a given CSS property and whose value is parsed as a value of that property. Presentation attributes contribute to the [author level](https://drafts.csswg.org/css-cascade-3/#preshint) of the cascade, followed by all other author-level style sheets, and have specificity 0.

Since presentation attributes are parsed as CSS values, not declarations, an [!important declaration](https://www.w3.org/TR/2011/REC-CSS2-20110607/cascade.html#important-rules) within a presentation attribute will cause it to have an [invalid value](types.md#TermInvalidValue). See [Attribute syntax](types.md#presentation-attribute-css-value) for details on how presentation attributes are parsed.

Not all style properties that can affect SVG rendering have a corresponding presentation attribute. Other attributes (which happen to share the name of a style property) must not be parsed as a presentation attribute and must not affect CSS cascading and inheritance. Also, only elements in the SVG namespace support presentation attributes. Most SVG presentation attributes may be specified on any element in the SVG namespace where there is not a name clash with an existing attribute. However, the [geometry properties](geometry.md#geometry-properties) only have equivalent presentation attributes on designated elements. Attributes of the same name on other elements must not affect CSS cascading and inheritance.

Except as noted in the table for the [transform](coords.md#TransformProperty) presentation attributes, the presentation attribute name is the same as the property name, in lower-case letters.

<table>
<colgroup>
<col style="width: 50%" />
<col style="width: 50%" />
</colgroup>
<thead>
<tr>
<th>Properties with a presentation attribute</th>
<th>Elements that support the presentation attribute</th>
</tr>
</thead>
<tbody>
<tr>
<td><a href="geometry.md#CxProperty">cx</a>, <a href="geometry.md#CyProperty">cy</a></td>
<td>‘<a href="shapes.md#CircleElement">circle</a>’ and ‘<a href="shapes.md#EllipseElement">ellipse</a>’</td>
</tr>
<tr>
<td><a href="geometry.md#Sizing">height</a>, <a href="geometry.md#Sizing">width</a>, <a href="geometry.md#XProperty">x</a>, <a href="geometry.md#YProperty">y</a></td>
<td>‘<a href="embedded.md#ForeignObjectElement">foreignObject</a>’, ‘<a href="embedded.md#ImageElement">image</a>’, ‘<a href="shapes.md#RectElement">rect</a>’, ‘<a href="struct.md#SVGElement">svg</a>’, ‘<a href="struct.md#SymbolElement">symbol</a>’, and ‘<a href="struct.md#UseElement">use</a>’</td>
</tr>
<tr>
<td><a href="geometry.md#RProperty">r</a></td>
<td>‘<a href="shapes.md#CircleElement">circle</a>’</td>
</tr>
<tr>
<td><a href="geometry.md#RxProperty">rx</a>, <a href="geometry.md#RyProperty">ry</a></td>
<td>‘<a href="shapes.md#EllipseElement">ellipse</a>’ and ‘<a href="shapes.md#RectElement">rect</a>’</td>
</tr>
<tr>
<td><a href="paths.md#DProperty">d</a></td>
<td>‘<a href="paths.md#PathElement">path</a>’</td>
</tr>
<tr>
<td><a href="painting.md#FillProperty">fill</a></td>
<td>Any element in the SVG namespace except for <a href="https://w3c.github.io/svgwg/specs/animations/#TermAnimationElement">animation elements</a>, which have a different ‘<a href="https://w3c.github.io/svgwg/specs/animations/#FillAttribute">fill</a>’ attribute.</td>
</tr>
<tr>
<td><a href="coords.md#TransformProperty">transform</a></td>
<td>For historical reasons, the <a href="coords.md#TransformProperty">transform</a> property gets represented by different presentation attributes depending on the SVG element it applies to:
<dl>
<dt><a href="coords.md#TransformProperty">transform</a></dt>
<dd>
Any element in the SVG namespace with the exception of the ‘<a href="pservers.md#PatternElement">pattern</a>’, ‘<a href="pservers.md#LinearGradientElement">linearGradient</a>’ and ‘<a href="pservers.md#RadialGradientElement">radialGradient</a>’ elements.
</dd>
<dt>‘<a href="pservers.md#PatternElementPatternTransformAttribute">patternTransform</a>’</dt>
<dd>
‘<a href="pservers.md#PatternElement">pattern</a>’. ‘<a href="pservers.md#PatternElementPatternTransformAttribute">patternTransform</a>’ gets mapped to the <a href="coords.md#TransformProperty">transform</a> CSS property [<a href="refs.md#ref-css-transforms-1">css-transforms-1</a>].
</dd>
<dt>‘<a href="pservers.md#LinearGradientElementGradientTransformAttribute">gradientTransform</a>’</dt>
<dd>
‘<a href="pservers.md#LinearGradientElement">linearGradient</a>’ and ‘<a href="pservers.md#RadialGradientElement">radialGradient</a>’ elements. ‘<a href="pservers.md#LinearGradientElementGradientTransformAttribute">gradientTransform</a>’ gets mapped to the <a href="coords.md#TransformProperty">transform</a> CSS property [<a href="refs.md#ref-css-transforms-1">css-transforms-1</a>].
</dd>
</dl></td>
</tr>
<tr>
<td><a href="text.md#AlignmentBaselineProperty">alignment-baseline</a>, <a href="text.md#BaselineShiftProperty">baseline-shift</a>, <a href="https://drafts.csswg.org/css-masking-1/#the-clip-path">clip-path</a>, <a href="https://drafts.csswg.org/css-masking-1/#the-clip-rule">clip-rule</a>, <a href="painting.md#ColorProperty">color</a>, <a href="painting.md#ColorInterpolationProperty">color-interpolation</a>, <a href="https://drafts.csswg.org/filter-effects-1/#ColorInterpolationFiltersProperty">color-interpolation-filters</a>, <a href="https://www.w3.org/TR/css-ui-3/#cursor">cursor</a>, <a href="text.md#DirectionProperty">direction</a>, <a href="render.md#VisibilityControl">display</a>, <a href="text.md#DominantBaselineProperty">dominant-baseline</a>, <a href="painting.md#FillOpacityProperty">fill-opacity</a>, <a href="painting.md#FillRuleProperty">fill-rule</a>, <a href="https://drafts.csswg.org/filter-effects-1/#FilterProperty">filter</a>, <a href="https://drafts.csswg.org/filter-effects-1/#FloodColorProperty">flood-color</a>, <a href="https://drafts.csswg.org/filter-effects-1/#FloodOpacityProperty">flood-opacity</a>, <a href="https://www.w3.org/TR/css-fonts-3/#font-family-prop">font-family</a>, <a href="https://www.w3.org/TR/css-fonts-3/#font-size-prop">font-size</a>, <a href="https://www.w3.org/TR/css-fonts-3/#font-size-adjust-prop">font-size-adjust</a>, <a href="https://www.w3.org/TR/css-fonts-3/#font-stretch-prop">font-stretch</a>, <a href="https://www.w3.org/TR/css-fonts-3/#font-style-prop">font-style</a>, <a href="https://www.w3.org/TR/css-fonts-3/#propdef-font-variant">font-variant</a>, <a href="https://www.w3.org/TR/css-fonts-3/#font-weight-prop">font-weight</a>, <a href="text.md#GlyphOrientationVerticalProperty">glyph-orientation-vertical</a>, <a href="painting.md#ImageRenderingProperty">image-rendering</a>, <a href="https://www.w3.org/TR/css-text-3/#letter-spacing-property">letter-spacing</a>, <a href="https://drafts.csswg.org/filter-effects-1/#LightingColorProperty">lighting-color</a>, <a href="painting.md#MarkerEndProperty">marker-end</a>, <a href="painting.md#MarkerMidProperty">marker-mid</a>, <a href="painting.md#MarkerStartProperty">marker-start</a>, <a href="https://drafts.csswg.org/css-masking-1/#propdef-mask">mask</a>, <a href="https://drafts.csswg.org/css-masking-1/#propdef-mask-type">mask-type</a>, <a href="render.md#ObjectAndGroupOpacityProperties">opacity</a>, <a href="render.md#OverflowAndClipProperties">overflow</a>, <a href="painting.md#PaintOrderProperty">paint-order</a>, <a href="interact.md#PointerEventsProperty">pointer-events</a>, <a href="painting.md#ShapeRenderingProperty">shape-rendering</a>, <a href="pservers.md#StopColorProperty">stop-color</a>, <a href="pservers.md#StopOpacityProperty">stop-opacity</a>, <a href="painting.md#StrokeProperty">stroke</a>, <a href="painting.md#StrokeDasharrayProperty">stroke-dasharray</a>, <a href="painting.md#StrokeDashoffsetProperty">stroke-dashoffset</a>, <a href="painting.md#StrokeLinecapProperty">stroke-linecap</a>, <a href="painting.md#StrokeLinejoinProperty">stroke-linejoin</a>, <a href="painting.md#StrokeMiterlimitProperty">stroke-miterlimit</a>, <a href="painting.md#StrokeOpacityProperty">stroke-opacity</a>, <a href="painting.md#StrokeWidthProperty">stroke-width</a>, <a href="text.md#TextAnchorProperty">text-anchor</a>, <a href="text.md#TextDecorationProperties">text-decoration</a>, <a href="text.md#TextOverflowProperty">text-overflow</a>, <a href="painting.md#TextRenderingProperty">text-rendering</a>, <a href="https://drafts.csswg.org/css-transforms/#transform-origin-property">transform-origin</a>, <a href="https://www.w3.org/TR/css-writing-modes-3/#unicode-bidi">unicode-bidi</a>, <a href="coords.md#VectorEffectProperty">vector-effect</a>, <a href="render.md#VisibilityControl">visibility</a>, <a href="https://www.w3.org/TR/css-text-3/#white-space-property">white-space</a>, <a href="https://www.w3.org/TR/css-text-3/#word-spacing-property">word-spacing</a>, <a href="text.md#WritingModeProperty">writing-mode</a></td>
<td>Any element in the SVG namespace.</td>
</tr>
</tbody>
</table>

Note that ‘cx’, ‘cy’, ‘r’, ‘x’, ‘y’, ‘width’ and ‘height’ attributes are not always presentation attributes. For example, the ‘[x](text.md#TextElementXAttribute)’ attribute on ‘[text](text.md#TextElement)’ and ‘[tspan](text.md#TextElement)’ is not a presentation attribute for the [x](geometry.md#XProperty) property, and the ‘[r](pservers.md#RadialGradientElementRAttribute)’ attribute on a ‘[radialGradient](pservers.md#RadialGradientElement)’ is not a presentation attribute for the [r](geometry.md#RProperty) property.

In the future, any new properties that apply to SVG content will not gain presentation attributes. Therefore, authors are suggested to use styling properties, either through inline ‘[style](#StyleAttribute)’ properties or style sheets, rather than presentation attributes, for styling SVG content.

Animation of presentation attributes is equivalent to animating the corresponding property.

## 6.7. Required properties[](#RequiredProperties)

The following properties must be supported by all SVG user agents:

- all properties defined in this specification
- the [display](render.md#VisibilityControl), [overflow](render.md#OverflowAndClipProperties) and [visibility](render.md#VisibilityControl) properties \[[CSS2](refs.md#ref-css2)\]
- the [cursor](https://www.w3.org/TR/css-ui-3/#cursor) and [text-overflow](text.md#TextOverflowProperty) property \[[css-overflow-3](refs.md#ref-css-overflow-3)\]
- the [clip-path](https://drafts.csswg.org/css-masking-1/#the-clip-path), [clip-rule](https://drafts.csswg.org/css-masking-1/#the-clip-rule) and [mask](https://drafts.csswg.org/css-masking-1/#propdef-mask) properties \[[css-masking-1](refs.md#ref-css-masking-1)\]
- the [color](painting.md#ColorProperty) and [opacity](render.md#ObjectAndGroupOpacityProperties) properties \[[css-color-3](refs.md#ref-css-color-3)\]
- the [color-interpolation-filters](https://drafts.csswg.org/filter-effects-1/#ColorInterpolationFiltersProperty), [filter](https://drafts.csswg.org/filter-effects-1/#FilterProperty), [flood-color](https://drafts.csswg.org/filter-effects-1/#FloodColorProperty), [flood-opacity](https://drafts.csswg.org/filter-effects-1/#FloodOpacityProperty) and [lighting-color](https://drafts.csswg.org/filter-effects-1/#LightingColorProperty) properties \[[filter-effects-1](refs.md#ref-filter-effects-1)\]
- the [isolation](https://www.w3.org/TR/2015/CR-compositing-1-20150113/#isolation) property \[[compositing-1](refs.md#ref-compositing-1)\]
- the [transform](coords.md#TransformProperty), [transform-box](https://drafts.csswg.org/css-transforms/#transform-box) and [transform-origin](https://drafts.csswg.org/css-transforms/#transform-origin-property) properties \[[css-transforms-1](refs.md#ref-css-transforms-1)\]
- the [letter-spacing](https://www.w3.org/TR/css-text-3/#letter-spacing-property), [text-align](https://www.w3.org/TR/css-text-3/#text-align-property), [text-align-last](https://www.w3.org/TR/css-text-3/#text-align-last-property), [text-indent](https://www.w3.org/TR/css-text-3/#text-indent-property) and [word-spacing](https://www.w3.org/TR/css-text-3/#word-spacing-property) properties \[[css-text-3](refs.md#ref-css-text-3)\]
- the [white-space](https://www.w3.org/TR/css-text-3/#white-space-property) property \[[css-text-4](refs.md#ref-css-text-4)\]
- the [vertical-align](https://drafts.csswg.org/css-inline/#transverse-alignment), [dominant-baseline](text.md#DominantBaselineProperty), [alignment-baseline](text.md#AlignmentBaselineProperty), and [baseline-shift](text.md#BaselineShiftProperty) properties \[[css-inline-3](refs.md#ref-css-inline-3)\]
- the [direction](text.md#DirectionProperty), [text-orientation](https://www.w3.org/TR/css3-writing-modes/#text-orientation) and [writing-mode](text.md#WritingModeProperty) properties \[[css-writing-modes-3](refs.md#ref-css-writing-modes-3)\]
- the [font](https://www.w3.org/TR/css-fonts-3/#font-prop), [font-family](https://www.w3.org/TR/css-fonts-3/#font-family-prop), [font-feature-settings](https://www.w3.org/TR/css-fonts-3/#font-feature-settings-prop), [font-kerning](https://www.w3.org/TR/css-fonts-3/#font-kerning-prop), [font-size](https://www.w3.org/TR/css-fonts-3/#font-size-prop), [font-size-adjust](https://www.w3.org/TR/css-fonts-3/#font-size-adjust-prop), [font-stretch](https://www.w3.org/TR/css-fonts-3/#font-stretch-prop), [font-style](https://www.w3.org/TR/css-fonts-3/#font-style-prop), [font-variant](https://www.w3.org/TR/css-fonts-3/#propdef-font-variant) (along with its subproperties) and [font-weight](https://www.w3.org/TR/css-fonts-3/#font-weight-prop) properties \[[css-fonts-3](refs.md#ref-css-fonts-3)\]
- the [text-decoration](text.md#TextDecorationProperties), [text-decoration-line](text.md#TextDecorationProperties), [text-decoration-style](text.md#TextDecorationProperties) and [text-decoration-color](text.md#TextDecorationProperties) properties \[[css-text-decor-3](refs.md#ref-css-text-decor-3)\]

## 6.8. User agent style sheet[](#UAStyleSheet)

The following [user agent style sheet](https://www.w3.org/TR/2011/REC-CSS2-20110607/cascade.html#cascade) must be applied in all SVG user agents.


    @namespace url(http://www.w3.org/2000/svg);
    @namespace xml url(http://www.w3.org/XML/1998/namespace);

    svg:not(:root), image, marker, pattern, symbol { overflow: hidden; }

    *:not(svg),
    *:not(foreignObject) > svg {
      transform-origin: 0 0;
    }

    *[xml|space=preserve] {
      white-space-collapse: preserve-spaces;
    }

    :link, :visited {
      cursor: pointer;
    }

In addition, all interactive user agents are required to apply distinctive styles to the `:focus` pseudo-class (normally using the `outline` property) and the `::selection` pseudo-element (using an appropriate highlighting technique, such as redrawing the selected glyphs with inverse colors).

CSS Transforms defines that the initial value for [transform-origin](https://drafts.csswg.org/css-transforms/#transform-origin-property) is 50% 50%. Since elements in SVG must, by default, transform around their origin at (0, 0), [transform-origin](https://drafts.csswg.org/css-transforms/#transform-origin-property) is overridden and set to a default value of 0 0 for all SVG elements (except for root ‘[svg](struct.md#SVGElement)’ elements and ‘[svg](struct.md#SVGElement)’ elements that are the child of a ‘[foreignObject](embedded.md#ForeignObjectElement)’ element or an element in a non-SVG namespace; these elements must transform around their center). \[[css-transforms-1](refs.md#ref-css-transforms-1)\]

The OpenType specification [requires an additional user agent style sheet](https://www.microsoft.com/typography/otspec/svg.htm) to be applied when processing \[[OPENTYPE](refs.md#ref-opentype)\]. It is as follows:

    @namespace svg url(http://www.w3.org/2000/svg);

    svg|text, svg|foreignObject {
      display: none !important;
    }

    :root {
      fill: context-fill;
      fill-opacity: context-fill-opacity;
      stroke: context-stroke;
      stroke-opacity: context-stroke-opacity;
      stroke-width: context-value;
      stroke-dasharray: context-value;
      stroke-dashoffset: context-value;
    }

The [context-fill](painting.md#context-paint) and [context-stroke](painting.md#context-paint) keywords are as defined in this specification, where the [context element](painting.md#TermContextElement) for a font glyph is the corresponding [text content element](text.md#TermTextContentElement). The other keywords are as defined in the OpenType specification, and ensure that the style values from the [text content element](text.md#TermTextContentElement) are propagated to the font glyphs, with appropriate adjustments for the change in the coordinate system \[[OPENTYPE](refs.md#ref-opentype)\].

## 6.9. Required CSS features[](#RequiredCSSFeatures)

Besides the features described above, the following CSS features must be also supported in SVG user agents:

- in XML documents, external CSS style sheets using the [\<?xml-stylesheet?\>](https://www.w3.org/TR/xml-stylesheet) processing instruction \[[xml-stylesheet](refs.md#ref-xml-stylesheet)\]
- [@media](https://www.w3.org/TR/2011/REC-CSS2-20110607/media.html#at-media-rule), [@import](https://www.w3.org/TR/2011/REC-CSS2-20110607/cascade.html#at-import) and [@charset](https://www.w3.org/TR/2011/REC-CSS2-20110607/syndata.html#charset) rules within style sheets, as defined in CSS 2.1
- [@font-face](https://www.w3.org/TR/2011/WD-css3-fonts-20111004/#font-face-rule) rules within style sheets \[[css-fonts-3](refs.md#ref-css-fonts-3)\]
- all pseudo-classes defined in CSS 2.1 (including :hover, :link, :active, :visited, :focus, :first-child and :lang)
- the ::first-letter and ::first-line pseudo-elements defined in CSS 2.1 (on ‘[text](text.md#TextElement)’ elements)

## 6.10. DOM interfaces[](#DOMInterfaces)

### 6.10.1. Interface SVGStyleElement[](#InterfaceSVGStyleElement)

An [SVGStyleElement](#InterfaceSVGStyleElement) object represents a ‘[style](#StyleElement)’ element in the DOM.

    [Exposed=Window]
    interface SVGStyleElement : SVGElement {
      [Reflect] attribute DOMString type;
      [Reflect] attribute DOMString media;
      [Reflect] attribute DOMString title;
      attribute boolean disabled;
    };

    SVGStyleElement includes LinkStyle;
