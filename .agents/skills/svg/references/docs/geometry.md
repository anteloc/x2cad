# Chapter 7: Geometry Properties

Beside SVG's styling properties, SVG also defines <span class="dfn">geometry properties</span>. Geometry properties describe the position and dimension of the [graphics element](struct.md#TermGraphicsElement)s ‘[circle](shapes.md#CircleElement)’, ‘[ellipse](shapes.md#EllipseElement)’, ‘[rect](shapes.md#RectElement)’, ‘[image](embedded.md#ImageElement)’, ‘[foreignObject](embedded.md#ForeignObjectElement)’ and the ‘[svg](struct.md#SVGElement)’ element.

The [cx](#CxProperty), [cy](#CyProperty), [x](#XProperty) and [y](#YProperty) properties accept negative values. The [r](#RProperty), [rx](#RxProperty), [ry](#RyProperty), [width](#Sizing) and [height](#Sizing) properties do not: a negative [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) is [invalid](types.md#TermInvalidValue). When an invalid negative value is specified for one of these properties, whether through a presentation attribute or a CSS declaration, it must be treated as if the property's [initial value](types.md#TermInitialValue) had been specified: auto for [rx](#RxProperty), [ry](#RyProperty), [width](#Sizing) and [height](#Sizing), and 0 for [r](#RProperty). A negative value therefore never puts the element into an error state; the @@ unknown term "used value" is determined by the property's normal resolution rules. The following table summarizes this handling.

| Property | Value | Initial | Negative allowed? | Negative computes to | Used value of a negative value |
|----|----|----|----|----|----|
| [cx](#CxProperty), [cy](#CyProperty) | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) | 0 | yes | the specified value (kept as-is) | the negative value (translates the shape) |
| [r](#RProperty) | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) | 0 | no | 0 | 0; a ‘[circle](shapes.md#CircleElement)’ with [r](#RProperty) = 0 is not rendered |
| [rx](#RxProperty), [ry](#RyProperty) | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) \| auto | auto | no | auto | resolved as auto: equal to the used value of the other radius, or 0 if the other radius is also auto or negative. An ‘[ellipse](shapes.md#EllipseElement)’ with a resolved radius of 0 is not rendered. |
| [width](#Sizing), [height](#Sizing) | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) \| auto | auto | no | auto | resolved as auto per the [sizing table](#Sizing): 100% for the outermost ‘[svg](struct.md#SVGElement)’, the intrinsic size for ‘[image](embedded.md#ImageElement)’, and 0 for all other elements. |

Handling of negative values for the geometry properties

## 7.1. Horizontal center coordinate: The ‘cx’ property[](#CX)

|  |  |
|----|----|
| Name: | <span class="dfn">cx</span> |
| Value: | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) |
| Initial: | 0 |
| Applies to: | ‘[circle](shapes.md#CircleElement)’ and ‘[ellipse](shapes.md#EllipseElement)’ elements |
| Inherited: | no |
| Percentages: | refer to the width of the current SVG viewport (see [Units](coords.md#Units)) |
| Media: | visual |
| Computed value: | an absolute length or percentage |
| [Animation type](https://www.w3.org/TR/web-animations-1/#animation-type): | by computed value |

The [cx](#CxProperty) property describes the horizontal center coordinate of the position of the element.

Negative values are permitted for [cx](#CxProperty); a negative value translates the center of the shape and does not disable rendering, unlike [r](#RProperty), [rx](#RxProperty) and [ry](#RyProperty) (see the [handling of negative values](#geometry-negative-values)).

## 7.2. Vertical center coordinate: The ‘cy’ property[](#CY)

|  |  |
|----|----|
| Name: | <span class="dfn">cy</span> |
| Value: | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) |
| Initial: | 0 |
| Applies to: | ‘[circle](shapes.md#CircleElement)’ and ‘[ellipse](shapes.md#EllipseElement)’ elements |
| Inherited: | no |
| Percentages: | refer to the height of the current SVG viewport (see [Units](coords.md#Units)) |
| Media: | visual |
| Computed value: | an absolute length or percentage |
| [Animation type](https://www.w3.org/TR/web-animations-1/#animation-type): | by computed value |

The [cy](#CyProperty) property describes the vertical center coordinate of the position of the element.

Negative values are permitted for [cy](#CyProperty); a negative value translates the center of the shape and does not disable rendering (see the [handling of negative values](#geometry-negative-values)).

## 7.3. Radius: The ‘r’ property[](#R)

|  |  |
|----|----|
| Name: | <span class="dfn">r</span> |
| Value: | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) |
| Initial: | 0 |
| Applies to: | ‘[circle](shapes.md#CircleElement)’ element |
| Inherited: | no |
| Percentages: | refer to the normalized diagonal of the current SVG viewport (see [Units](coords.md#Units)) |
| Media: | visual |
| Computed value: | an absolute length or percentage |
| [Animation type](https://www.w3.org/TR/web-animations-1/#animation-type): | by computed value |

The [r](#RProperty) property describes the radius of the ‘[circle](shapes.md#CircleElement)’ element.

A negative value for [r](#RProperty) is [invalid](types.md#TermInvalidValue); it is treated as if 0 had been specified (see the [handling of negative values](#geometry-negative-values)), so the ‘[circle](shapes.md#CircleElement)’ is not rendered.

## 7.4. Horizontal radius: The ‘rx’ property[](#RX)

|  |  |
|----|----|
| Name: | <span class="dfn">rx</span> |
| Value: | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) \| auto |
| Initial: | auto |
| Applies to: | ‘[ellipse](shapes.md#EllipseElement)’, ‘[rect](shapes.md#RectElement)’ elements |
| Inherited: | no |
| Percentages: | refer to the width of the current SVG viewport (see [Units](coords.md#Units)) |
| Media: | visual |
| Computed value: | an absolute length or percentage |
| [Animation type](https://www.w3.org/TR/web-animations-1/#animation-type): | by computed value |

The [rx](#RxProperty) property describes the horizontal radius of the ‘[ellipse](shapes.md#EllipseElement)’ element and the curve radius of the ‘[rect](shapes.md#RectElement)’ element. When the computed value of ‘rx’ is auto, the used radius is equal to the absolute length used for [ry](#RyProperty), creating a circular arc. If both ‘rx’ and ‘ry’ have a computed value of auto, the used value is 0.

Regardless of how the value is calculated, the used value of ‘rx’ for a ‘[rect](shapes.md#RectElement)’ is never more than 50% of the used value of [width](#Sizing) for the same shape.

The auto behavior is new in SVG 2 for ‘[ellipse](shapes.md#EllipseElement)’, matching the behavior for ‘[rect](shapes.md#RectElement)’ elements when [rx](#RxProperty) was not specified.

A negative value for [rx](#RxProperty) is [invalid](types.md#TermInvalidValue); it is treated as if auto had been specified (see the [handling of negative values](#geometry-negative-values)). It therefore resolves like auto: to the used value of [ry](#RyProperty), or to 0 if [ry](#RyProperty) is also auto or negative.

## 7.5. Vertical radius: The ‘ry’ property[](#RY)

|  |  |
|----|----|
| Name: | <span class="dfn">ry</span> |
| Value: | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) \| auto |
| Initial: | auto |
| Applies to: | ‘[ellipse](shapes.md#EllipseElement)’, ‘[rect](shapes.md#RectElement)’ |
| Inherited: | no |
| Percentages: | refer to the height of the current SVG viewport (see [Units](coords.md#Units)) |
| Media: | visual |
| Computed value: | an absolute length or percentage |
| Animatable type: | by computed value |

The [ry](#RyProperty) property describes the vertical radius of the ‘[ellipse](shapes.md#EllipseElement)’ element and the vertical curve radius of the ‘[rect](shapes.md#RectElement)’ element. When the computed value of ‘ry’ is auto, the used radius is equal to the absolute length used for [rx](#RxProperty), creating a circular arc. If both ‘rx’ and ‘ry’ have a computed value of auto, the used value is 0.

Regardless of how the value is calculated, the used value of ‘ry’ for a ‘[rect](shapes.md#RectElement)’ is never more than 50% of the used value of [height](#Sizing) for the same shape.

The auto behavior is new in SVG 2 for ‘[ellipse](shapes.md#EllipseElement)’, matching the behavior for ‘[rect](shapes.md#RectElement)’ elements when [ry](#RyProperty) was not specified.

A negative value for [ry](#RyProperty) is [invalid](types.md#TermInvalidValue); it is treated as if auto had been specified (see the [handling of negative values](#geometry-negative-values)). It therefore resolves like auto: to the used value of [rx](#RxProperty), or to 0 if [rx](#RxProperty) is also auto or negative.

## 7.6. Horizontal coordinate: The ‘x’ property[](#X)

|  |  |
|----|----|
| Name: | <span class="dfn">x</span> |
| Value: | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) |
| Initial: | 0 |
| Applies to: | ‘[svg](struct.md#SVGElement)’, ‘[rect](shapes.md#RectElement)’, ‘[image](embedded.md#ImageElement)’, ‘[foreignObject](embedded.md#ForeignObjectElement)’ elements |
| Inherited: | no |
| Percentages: | refer to the width of the current SVG viewport (see [Units](coords.md#Units)) |
| Media: | visual |
| Computed value: | an absolute length or percentage |
| [Animation type](https://www.w3.org/TR/web-animations-1/#animation-type): | by computed value |

The [x](#XProperty) property describes the horizontal coordinate of the position of the element.

## 7.7. Vertical coordinate: The ‘y’ property[](#Y)

|  |  |
|----|----|
| Name: | <span class="dfn">y</span> |
| Value: | [\<length-percentage\>](https://www.w3.org/TR/css-values/#typedef-length-percentage) |
| Initial: | 0 |
| Applies to: | ‘[svg](struct.md#SVGElement)’, ‘[rect](shapes.md#RectElement)’, ‘[image](embedded.md#ImageElement)’, ‘[foreignObject](embedded.md#ForeignObjectElement)’ elements |
| Inherited: | no |
| Percentages: | refer to the height of the current SVG viewport (see [Units](coords.md#Units)) |
| Media: | visual |
| Computed value: | an absolute length or percentage |
| [Animation type](https://www.w3.org/TR/web-animations-1/#animation-type): | by computed value |

The [y](#YProperty) property describes the vertical coordinate of the position of the element.

## 7.8. Sizing properties: the effect of the ‘width’ and ‘height’ properties[](#Sizing)

See the CSS 2.1 specification for the definitions of [width](https://www.w3.org/TR/CSS21/visudet.html#propdef-width) and [height](https://www.w3.org/TR/CSS21/visudet.html#propdef-height).

The CSS [width](#Sizing) and [height](#Sizing) properties are used for sizing some SVG elements. Specifically, they are used to size ‘[rect](shapes.md#RectElement)’, ‘[image](embedded.md#ImageElement)’, ‘[foreignObject](embedded.md#ForeignObjectElement)’, and the outermost ‘[svg](struct.md#SVGElement)’ element. All of these elements have ‘width’ and ‘height’ presentation attributes. The properties are also used for laying out embedded elements from the HTML namespace.

Other SVG elements, such as nested ‘[svg](struct.md#SVGElement)’ elements, the ‘[use](struct.md#UseElement)’ element, and the ‘[symbol](struct.md#SymbolElement)’ element, also have ‘width’ and ‘height’ attributes, but do not accept them as CSS properties. On these elements, the width and height must be specified as XML attributes; CSS properties with the same names are ignored.

The used value of [width](#Sizing) may be constrained by the value of the [max-width](https://www.w3.org/TR/CSS21/visudet.html#propdef-max-width) and [min-width](https://www.w3.org/TR/CSS21/visudet.html#propdef-max-width) properties. The used value of [height](#Sizing) may be constrained by the value of the [max-height](https://www.w3.org/TR/CSS21/visudet.html#propdef-max-height) and [min-height](https://www.w3.org/TR/CSS21/visudet.html#propdef-max-height) properties.

The following table summarizes how the value auto for [width](#Sizing) and [height](#Sizing) is treated on different elements:

| Element | Value | Treated as |
|----|----|----|
| ‘[svg](struct.md#SVGElement)’ | auto | 100% |
| ‘[image](embedded.md#ImageElement)’ | auto | Calculated from the referenced image's intrinsic dimensions and aspect ratio, according to the CSS [Default Sizing Algorithm](https://www.w3.org/TR/css3-images/#default-sizing-algorithm) |
| All other elements | auto | 0 |

New in SVG 2. Images embedded in SVG can now be auto-sized to the intrinsic size, or scaled to a fixed height or width according to the intrinsic aspect ratio. This matches the behavior of embedded images in HTML.

This means that, for example, a ‘[foreignObject](embedded.md#ForeignObjectElement)’ object element will not shrink-wrap to its contents if auto is used.
