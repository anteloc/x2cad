# Appendix H: Property Index

*This appendix is informative, not normative.*

<table>
<colgroup>
<col style="width: 11%" />
<col style="width: 11%" />
<col style="width: 11%" />
<col style="width: 11%" />
<col style="width: 11%" />
<col style="width: 11%" />
<col style="width: 11%" />
<col style="width: 11%" />
<col style="width: 11%" />
</colgroup>
<thead>
<tr>
<th>Name</th>
<th>Values</th>
<th>Initial value</th>
<th>Applies to</th>
<th title="Inherited">Inh.</th>
<th>Percentages</th>
<th>Media</th>
<th><a href="https://www.w3.org/TR/web-animations-1/#animation-type">Animation type</a></th>
<th>Computed value</th>
</tr>
</thead>
<tbody>
<tr>
<th><a href="painting.md#ColorInterpolationProperty">color-interpolation</a></th>
<td>auto | sRGB | linearRGB</td>
<td>sRGB</td>
<td><a href="struct.md#TermContainerElement">container elements</a>, <a href="struct.md#TermGraphicsElement">graphics elements</a>, <a href="pservers.md#TermGradientElement">gradient elements</a>, ‘<a href="struct.md#UseElement">use</a>’ and ‘<a href="https://w3c.github.io/svgwg/specs/animations/#AnimateElement">animate</a>’</td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="geometry.md#CxProperty">cx</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a></td>
<td>0</td>
<td>‘<a href="shapes.md#CircleElement">circle</a>’ and ‘<a href="shapes.md#EllipseElement">ellipse</a>’ elements</td>
<td>no</td>
<td>refer to the width of the current SVG viewport (see <a href="coords.md#Units">Units</a>)</td>
<td>by computed value</td>
<td>an absolute length or percentage</td>
<td></td>
</tr>
<tr>
<th><a href="geometry.md#CyProperty">cy</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a></td>
<td>0</td>
<td>‘<a href="shapes.md#CircleElement">circle</a>’ and ‘<a href="shapes.md#EllipseElement">ellipse</a>’ elements</td>
<td>no</td>
<td>refer to the height of the current SVG viewport (see <a href="coords.md#Units">Units</a>)</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>an absolute length or percentage</td>
</tr>
<tr>
<th><a href="painting.md#FillProperty">fill</a></th>
<td>&lt;paint&gt; (See <a href="painting.md#SpecifyingPaint">Specifying paint</a>)</td>
<td>black</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>as specified, but with <a href="https://www.w3.org/TR/css3-values/#colors">&lt;color&gt;</a> values computed and <a href="https://www.w3.org/TR/css3-values/#url-value">&lt;url&gt;</a> values made absolute</td>
</tr>
<tr>
<th><a href="painting.md#FillOpacityProperty">fill-opacity</a></th>
<td>&lt;‘<a href="render.md#ObjectAndGroupOpacityProperties">opacity</a>’&gt;</td>
<td>1</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>the specified value converted to a number, clamped to the range [0,1]</td>
</tr>
<tr>
<th><a href="painting.md#FillRuleProperty">fill-rule</a></th>
<td>nonzero | evenodd</td>
<td>nonzero</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="painting.md#ImageRenderingProperty">image-rendering</a></th>
<td>auto | optimizeSpeed | optimizeQuality</td>
<td>auto</td>
<td>images</td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="painting.md#MarkerProperty">marker</a></th>
<td>see individual properties</td>
<td>see individual properties</td>
<td><a href="shapes.md#TermShapeElement">shapes</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>see individual properties</td>
</tr>
<tr>
<th><a href="painting.md#MarkerEndProperty">marker-end</a><br />
<a href="painting.md#MarkerMidProperty">marker-mid</a><br />
<a href="painting.md#MarkerStartProperty">marker-start</a></th>
<td>none | <a href="https://www.w3.org/TR/css3-values/#url-value">&lt;url&gt;</a></td>
<td>none</td>
<td><a href="shapes.md#TermShapeElement">shapes</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified, but with <a href="https://www.w3.org/TR/css3-values/#url-value">&lt;url&gt;</a> values (that are part of a <a href="painting.md#DataTypeMarkerRef">&lt;marker-ref&gt;</a>) made absolute</td>
</tr>
<tr>
<th><a href="painting.md#PaintOrderProperty">paint-order</a></th>
<td>normal | [ fill || stroke || markers ]</td>
<td>normal</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="interact.md#PointerEventsProperty">pointer-events</a></th>
<td>auto | bounding-box | visiblePainted | visibleFill | visibleStroke | visible |<br />
painted | fill | stroke | all | none</td>
<td>auto</td>
<td><a href="struct.md#TermContainerElement">container elements</a>, <a href="struct.md#TermGraphicsElement">graphics elements</a> and ‘<a href="struct.md#UseElement">use</a>’</td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="geometry.md#RProperty">r</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a></td>
<td>0</td>
<td>‘<a href="shapes.md#CircleElement">circle</a>’ element</td>
<td>no</td>
<td>refer to the normalized diagonal of the current SVG viewport (see <a href="coords.md#Units">Units</a>)</td>
<td>by computed value</td>
<td>an absolute length or percentage</td>
<td></td>
</tr>
<tr>
<th><a href="geometry.md#RxProperty">rx</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a> | auto</td>
<td>auto</td>
<td>‘<a href="shapes.md#EllipseElement">ellipse</a>’, ‘<a href="shapes.md#RectElement">rect</a>’ elements</td>
<td>no</td>
<td>refer to the width of the current SVG viewport (see <a href="coords.md#Units">Units</a>)</td>
<td>by computed value</td>
<td>an absolute length or percentage</td>
<td></td>
</tr>
<tr>
<th><a href="geometry.md#RyProperty">ry</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a> | auto</td>
<td>auto</td>
<td>‘<a href="shapes.md#EllipseElement">ellipse</a>’, ‘<a href="shapes.md#RectElement">rect</a>’ elements</td>
<td>no</td>
<td>refer to the height of the current SVG viewport (see <a href="coords.md#Units">Units</a>)</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>an absolute length or percentage</td>
</tr>
<tr>
<th><a href="painting.md#ShapeRenderingProperty">shape-rendering</a></th>
<td>auto | optimizeSpeed | crispEdges |<br />
geometricPrecision</td>
<td>auto</td>
<td><a href="shapes.md#TermShapeElement">shapes</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="pservers.md#StopColorProperty">stop-color</a></th>
<td>&lt;‘<a href="painting.md#ColorProperty">color</a>’&gt;</td>
<td>black</td>
<td>‘<a href="pservers.md#StopElement">stop</a>’ elements</td>
<td>no</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td></td>
</tr>
<tr>
<th><a href="pservers.md#StopOpacityProperty">stop-opacity</a></th>
<td>&lt;‘<a href="render.md#ObjectAndGroupOpacityProperties">opacity</a>’&gt;</td>
<td>1</td>
<td>‘<a href="pservers.md#StopElement">stop</a>’ elements</td>
<td>no</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>the specified value converted to a number, clamped to the range [0,1]</td>
</tr>
<tr>
<th><a href="painting.md#StrokeProperty">stroke</a></th>
<td>&lt;paint&gt; (See <a href="painting.md#SpecifyingPaint">Specifying paint</a>)</td>
<td>none</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>as specified, but with <a href="https://www.w3.org/TR/css3-values/#colors">&lt;color&gt;</a> values computed and <a href="https://www.w3.org/TR/css3-values/#url-value">&lt;url&gt;</a> values made absolute</td>
</tr>
<tr>
<th><a href="painting.md#StrokeDasharrayProperty">stroke-dasharray</a></th>
<td>none | &lt;dasharray&gt;</td>
<td>none</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>refer to the normalized diagonal of the current SVG viewport</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>See prose</td>
<td>as comma separated list of absolute lengths or percentages, numbers converted to absolute lengths first, or keyword specified</td>
</tr>
<tr>
<th><a href="painting.md#StrokeDashoffsetProperty">stroke-dashoffset</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a> | <a href="https://www.w3.org/TR/css3-values/#numbers">&lt;number&gt;</a></td>
<td>0</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>refer to the normalized diagonal of the current SVG viewport</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>as absolute length or percentage; numbers converted to absolute length first</td>
</tr>
<tr>
<th><a href="painting.md#StrokeLinecapProperty">stroke-linecap</a></th>
<td>butt | round | square</td>
<td>butt</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="painting.md#StrokeLinejoinProperty">stroke-linejoin</a></th>
<td>miter | round | bevel</td>
<td>miter</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="painting.md#StrokeMiterlimitProperty">stroke-miterlimit</a></th>
<td><a href="https://www.w3.org/TR/css3-values/#numbers">&lt;number&gt;</a> (non-negative)</td>
<td>4</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="painting.md#StrokeOpacityProperty">stroke-opacity</a></th>
<td>&lt;‘<a href="render.md#ObjectAndGroupOpacityProperties">opacity</a>’&gt;</td>
<td>1</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>the specified value converted to a number, clamped to the range [0,1]</td>
</tr>
<tr>
<th><a href="painting.md#StrokeWidthProperty">stroke-width</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a> | <a href="https://www.w3.org/TR/css3-values/#numbers">&lt;number&gt;</a></td>
<td>1px</td>
<td><a href="shapes.md#TermShapeElement">shapes</a> and <a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>refer to the normalized diagonal of the current SVG viewport</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>as absolute length or percentage; numbers converted to absolute length first</td>
</tr>
<tr>
<th><a href="text.md#TextAnchorProperty">text-anchor</a></th>
<td>start | middle | end</td>
<td>start</td>
<td><a href="text.md#TermTextContentElement">text content elements</a></td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="painting.md#TextRenderingProperty">text-rendering</a></th>
<td>auto | optimizeSpeed | optimizeLegibility |<br />
geometricPrecision</td>
<td>auto</td>
<td>‘<a href="text.md#TextElement">text</a>’ elements</td>
<td>yes</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="coords.md#VectorEffectProperty">vector-effect</a></th>
<td>non-scaling-stroke | none</td>
<td>none</td>
<td><a href="struct.md#TermGraphicsElement">graphics elements</a> and ‘<a href="struct.md#UseElement">use</a>’</td>
<td>no</td>
<td>N/A</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>discrete</td>
<td>as specified</td>
</tr>
<tr>
<th><a href="geometry.md#XProperty">x</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a></td>
<td>0</td>
<td>‘<a href="struct.md#SVGElement">svg</a>’, ‘<a href="shapes.md#RectElement">rect</a>’, ‘<a href="embedded.md#ImageElement">image</a>’, ‘<a href="embedded.md#ForeignObjectElement">foreignObject</a>’ elements</td>
<td>no</td>
<td>refer to the width of the current SVG viewport (see <a href="coords.md#Units">Units</a>)</td>
<td>by computed value</td>
<td>an absolute length or percentage</td>
<td></td>
</tr>
<tr>
<th><a href="geometry.md#YProperty">y</a></th>
<td><a href="https://www.w3.org/TR/css-values/#typedef-length-percentage">&lt;length-percentage&gt;</a></td>
<td>0</td>
<td>‘<a href="struct.md#SVGElement">svg</a>’, ‘<a href="shapes.md#RectElement">rect</a>’, ‘<a href="embedded.md#ImageElement">image</a>’, ‘<a href="embedded.md#ForeignObjectElement">foreignObject</a>’ elements</td>
<td>no</td>
<td>refer to the height of the current SVG viewport (see <a href="coords.md#Units">Units</a>)</td>
<td><a href="https://www.w3.org/TR/2008/REC-CSS2-20080411/media.html#visual-media-group">visual</a></td>
<td>by computed value</td>
<td>an absolute length or percentage</td>
</tr>
</tbody>
</table>

1.  <sup>\[1\]</sup> The [font](https://www.w3.org/TR/css-fonts-3/#font-prop), [font-size-adjust](https://www.w3.org/TR/css-fonts-3/#font-size-adjust-prop) and [stroke-dasharray](painting.md#StrokeDasharrayProperty) properties are animatable but do not support additive animation.
