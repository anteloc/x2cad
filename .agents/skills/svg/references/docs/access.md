# Appendix C: Accessibility Support

*This appendix is informative, not normative.*

## C.1. SVG Accessibility Features[](#AccessibilityAndSVG)

This appendix highlights the accessibility features of SVG and accessibility related specifications used to support SVG and the associated [W3C Web Content Accessibility Guidelines (WCAG) 2.0 \[WCAG2\]](https://www.w3.org/TR/WCAG21/) requirements they are designed to support.

[\[WCAG2\] Create content that can be presented in different ways (for example simpler layout) without losing information or structure: Information and Relationships.](https://www.w3.org/TR/WCAG21/#content-structure-separation)  
- Support for [aria-labelledby](https://www.w3.org/TR/wai-aria-1.1/#aria-labelledby) for label relationships.
- Support for [aria-describedby](https://www.w3.org/TR/wai-aria-1.1/#aria-describedby) for description relationships.
- Support for [aria-owns](https://www.w3.org/TR/wai-aria-1.1/#aria-owns) for structural relationships.
- Support for [aria-controls](https://www.w3.org/TR/wai-aria-1.1/#aria-controls) for control relationships where an element controls the content and or behavior of another element.
- The ‘[g](struct.md#GElement)’ for defined groupings.
- Support for the WAI-ARIA [group](https://www.w3.org/TR/wai-aria-1.1/#group) and [radiogroup](https://www.w3.org/TR/wai-aria-1.1/#radiogroup) roles.

<!-- -->

[\[WCAG2\] Keyboard Accessible: Make all functionality available from the keyboard.](https://www.w3.org/TR/WCAG21/#keyboard-operation)  
- [Focus support](interact.md#Focus) and the ‘[tabindex](struct.md#SVGElementTabindexAttribute)’ attribute for sequential focus navigation aligned with HTML
- [Keyboard Event attribute support along with Mouse Event support](interact.md#EventAttributes) for script authors
- [Keyboard Events](interact.md#SVGEvents) for script authors
- Script support for setting focus on each [SVG Element](types.md#InterfaceSVGElement) in the DOM
- Script support for acquiring the ‘[tabindex](struct.md#SVGElementTabindexAttribute)’ attribute on each [SVG Element](types.md#InterfaceSVGElement) in the DOM
- Script support for the HTML activeElement property in the [Document interface](struct.md#InterfaceDocumentExtensions)

<!-- -->

[\[WCAG2\] Navigable: Provide ways to help users navigate, find content, and determine where they are.](https://www.w3.org/TR/WCAG21/#navigation-mechanisms)  
- To enable bypassing of blocks of content SVG supports the: WAI-ARIA [landmark](https://www.w3.org/TR/wai-aria-1.1/#landmark_roles) roles.
- Supports ‘[title](struct.md#TitleElement)’ to provide page titles.
- Supports ‘[tabindex](struct.md#SVGElementTabindexAttribute)’ to provide a sequential focus navigation order.
- Supports the ‘[a](linking.md#AElement)’ element, enabling authors to supply the link purpose both from its content.
- Supports headings and labels through the use of the [heading](https://www.w3.org/TR/wai-aria-1.1/#heading) role with [aria-level](https://www.w3.org/TR/wai-aria-1.1/#aria-level), [aria-labelledby](https://www.w3.org/TR/wai-aria-1.1/#aria-labelledby) and [aria-label](https://www.w3.org/TR/wai-aria-1.1/#aria-label).
- Support visible focus by rendering visible focus on focused elements in the tab order.

<!-- -->

[\[WCAG2\] Readable: Make text content readable and understandable.](https://www.w3.org/TR/WCAG21/#meaning)  
- Supports the language of the page as well as its parts through the ‘[lang](struct.md#LangAttribute)’ attribute.

<!-- -->

[\[WCAG2\] Compatible: Maximize compatibility with current and future user agents, including assistive technologies.](https://www.w3.org/TR/WCAG21/#ensure-compat)  
- Supports Name, Role, and Value through the use of [WAI-ARIA attributes](struct.md#WAIARIAAttributes) and the ‘[title](struct.md#TitleElement)’ element.

<!-- -->

WAI-ARIA Support and text alternatives  
- [WAI-ARIA attributes](struct.md#WAIARIAAttributes)
- [Desc and Title text element alternatives](struct.md#DescriptionAndTitleElements)

## C.2. Supporting SVG Accessibility Specifications and Guidelines[](#SVGRelatedAccessibilityDocuments)

This section enumerates the SVG accessibility-related specifications and authoring guidelines.

Related SVG Accessibility Specifications for User Agents  
- The [SVG Accessibility API Mappings \[SVG-AAM\]](https://www.w3.org/TR/svg-aam-1.0/) specification.
- The [Core Accessibility API Mappings 1.1 \[CORE-AAM\]](https://www.w3.org/TR/core-aam-1.1/)specification.
- The [Accessible Name and Description: Computation and API Mappings 1.1 \[ACCNAME-AAM\]](https://www.w3.org/TR/accname-aam-1.1/) specification.

Related Specifications for Content Authors  
- [WAI-ARIA 1.1 \[WAI-ARIA\]](https://www.w3.org/TR/wai-aria-1.1/)
- [W3C Web Content Accessibility Guidelines (WCAG) 2.0 \[WCAG2\]](https://www.w3.org/TR/WCAG21/)
