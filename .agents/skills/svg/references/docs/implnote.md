<!-- Generated contents. Numbers are lines in this file. -->
- 14: B.1. Introduction[](#Introduction)
- 18: B.2. Elliptical arc parameter conversion[](#ArcImplementationNotes)
  - 26: B.2.1. Elliptical arc endpoint syntax[](#ArcSyntax)
  - 42: B.2.2. Parameterization alternatives[](#ArcParameterizationAlternatives)
  - 81: B.2.3. Conversion from center to endpoint parameterization[](#ArcConversionCenterToEndpoint)
  - 130: B.2.4. Conversion from endpoint to center parameterization[](#ArcConversionEndpointToCenter)
  - 232: B.2.5. Correction of out-of-range radii[](#ArcCorrectionOutOfRangeRadii)
- 274: B.3. Notes on generating high-precision geometry[](#NumericPrecisionImplementationNotes)
<!-- Source starts below. -->

# Appendix B: Implementation Notes

## B.1. Introduction[](#Introduction)

The following notes describe algorithms and other strategies which can be used by software developers when converting content to and from the formats required by features in the SVG language.

## B.2. Elliptical arc parameter conversion[](#ArcImplementationNotes)

To be consistent with other path segment notation, arcs in SVG paths are defined in terms of start and end points on the curve.

This parameterization of elliptical arcs will be referred to as *endpoint parameterization*. One of the advantages of endpoint parameterization is that it permits a consistent path syntax in which all path commands end in the coordinates of the new "current point".

However, this is not the only way of describing arc geometry used in software or mathematics. This section describes the alternative center parameterization, and how to convert it from and to SVG's endpoint parameterization.

### B.2.1. Elliptical arc endpoint syntax[](#ArcSyntax)

An elliptical arc, as represented in the SVG path command, is described by the following parameters in order:

(`x`<sub>1</sub>, `y`<sub>1</sub>) are the absolute coordinates of the current point on the path, obtained from the last two parameters of the previous path command.

`r`<sub>`x`</sub> and `r`<sub>`y`</sub> are the radii of the ellipse (also known as its semi-major and semi-minor axes).

`φ` is the angle from the x-axis of the current coordinate system to the x-axis of the ellipse.

`f`<sub>`A`</sub> is the large arc flag, and is 0 if an arc spanning less than or equal to 180 degrees is chosen, or 1 if an arc spanning greater than 180 degrees is chosen.

`f`<sub>`S`</sub> is the sweep flag, and is 0 if the line joining center to arc sweeps through decreasing angles, or 1 if it sweeps through increasing angles.

(`x`<sub>2</sub>, `y`<sub>2</sub>) are the absolute coordinates of the final point of the arc.

### B.2.2. Parameterization alternatives[](#ArcParameterizationAlternatives)

An arbitrary point (`x`, `y`) on the elliptical arc can be described by the 2-dimensional matrix equation:

(eq. 3.1)

$`\begin{pmatrix}
x \\
y
\end{pmatrix} = \begin{pmatrix}
{\cos\varphi} & {- \sin\varphi} \\
{\sin\varphi} & {\cos\varphi}
\end{pmatrix} \cdot \begin{pmatrix}
{r_{x}\cos\theta} \\
{r_{y}\sin\theta}
\end{pmatrix} + \begin{pmatrix}
c_{x} \\
c_{y}
\end{pmatrix}`$


        x = rx*cos(θ)*cos(φ) - ry*sin(θ)*sin(φ) + cx
        y = rx*cos(θ)*sin(φ) + ry*sin(θ)*cos(φ) + cy
      

(`c`<sub>`x`</sub>, `c`<sub>`y`</sub>) are the coordinates of the center of the ellipse.

`r`<sub>`x`</sub> and `r`<sub>`y`</sub> are the radii of the ellipse (also known as its semi-major and semi-minor axes).

`φ` is the angle from the x-axis of the current coordinate system to the x-axis of the ellipse.

`θ` is the angle around the arc that the point (`x`, `y`) lies at, and ranges from:

- `θ`<sub>1</sub> which is the start angle of the elliptical arc prior to the stretch and rotate operations.
- `θ`<sub>2</sub> which is the end angle of the elliptical arc prior to the stretch and rotate operations.
- Δ`θ` which is the difference between these two angles.

If one thinks of an ellipse as a circle that has been stretched and then rotated, then `θ`<sub>1</sub>, `θ`<sub>2</sub> and Δ`θ` are the start angle, end angle and sweep angle, respectively of the arc prior to the stretch and rotate operations. This leads to an alternate parameterization which is common among graphics APIs, which will be referred to as *center parameterization*. In the next sections, formulas are given for mapping in both directions between center parameterization and endpoint parameterization.

### B.2.3. Conversion from center to endpoint parameterization[](#ArcConversionCenterToEndpoint)

Given the following variables:

`c`<sub>`x`</sub> `c`<sub>`y`</sub> `r`<sub>`x`</sub> `r`<sub>`y`</sub> `φ` `θ`<sub>1</sub> Δ`θ`

the task is to find:

`x`<sub>1</sub> `y`<sub>1</sub> `x`<sub>2</sub> `y`<sub>2</sub> `f`<sub>`A`</sub> `f`<sub>`S`</sub>

This can be achieved using the following formulas:

|  |  |
|----|----|
| $`\begin{pmatrix}
x_{1} \\
y_{1}
\end{pmatrix} = \begin{pmatrix}
{cos\varphi} & {- sin\varphi} \\
{sin\varphi} & {cos\varphi}
\end{pmatrix} \cdot \begin{pmatrix}
{r_{x}~cos\theta_{1}} \\
{r_{y}~sin\theta_{1}}
\end{pmatrix} + \begin{pmatrix}
c_{x} \\
c_{y}
\end{pmatrix}`$ | (eq. 4.1) |
| $`\begin{pmatrix}
x_{2} \\
y_{2}
\end{pmatrix} = \begin{pmatrix}
{cos\varphi} & {- sin\varphi} \\
{sin\varphi} & {cos\varphi}
\end{pmatrix} \cdot \begin{pmatrix}
{r_{x}~cos\left( {\theta_{1} + \Delta\theta} \right)} \\
{r_{y}~sin\left( {\theta_{1} + \Delta\theta} \right)}
\end{pmatrix} + \begin{pmatrix}
c_{x} \\
c_{y}
\end{pmatrix}`$ | (eq. 4.2) |
| $`f_{A} = \begin{pmatrix}
{1~~\text{if}~~\left( {\Delta\theta} \right) > 180{^\circ}} \\
{\text{0}~~\text{if}~~\left( {\Delta\theta} \right) \leq 180{^\circ}}
\end{pmatrix}`$ | (eq. 4.3) |
| $`f_{S} = \begin{pmatrix}
{1{~~}\text{if}{~~}\Delta\theta~ > \ 0{^\circ}} \\
{\text{0}{~~}\text{if}{~~}\Delta\theta~ < \ 0{^\circ}}
\end{pmatrix}`$ | (eq. 4.4) |

### B.2.4. Conversion from endpoint to center parameterization[](#ArcConversionEndpointToCenter)

Given the following variables:

`x`<sub>1</sub> `y`<sub>1</sub> `x`<sub>2</sub> `y`<sub>2</sub> `f`<sub>`A`</sub> `f`<sub>`S`</sub> `r`<sub>`x`</sub> `r`<sub>`y`</sub> `φ`

the task is to find:

`c`<sub>`x`</sub> `c`<sub>`y`</sub> `θ`<sub>1</sub> Δ`θ`

The equations simplify after a translation which places the origin at the midpoint of the line joining (`x`<sub>1</sub>, `y`<sub>1</sub>) to (`x`<sub>2</sub>, `y`<sub>2</sub>), followed by a rotation to line up the coordinate axes with the axes of the ellipse. All transformed coordinates will be written with primes. They are computed as intermediate values on the way toward finding the required center parameterization variables. This procedure consists of the following steps:

- *Step 1: Compute* (`x`<sub>1</sub>′, `y`<sub>1</sub>′)

  |                                     |           |
  |-------------------------------------|-----------|
  | $`\begin{pmatrix}                   
   {x_{1}}' \\                          
   {y_{1}}'                             
   \end{pmatrix} = \begin{pmatrix}      
   {cos\varphi} & {sin\varphi} \\       
   {- sin\varphi} & {cos\varphi}        
   \end{pmatrix} \cdot \begin{pmatrix}  
   \frac{x_{1} - x_{2}}{2} \\           
   \frac{y_{1} - y_{2}}{2}              
   \end{pmatrix}`$                      | (eq. 5.1) |

- *Step 2: Compute* (`c`<sub>`x`</sub>′, `c`<sub>`y`</sub>′)

  |  |  |
  |----|----|
  | $`\begin{pmatrix}
  {c_{x}}' \\
  {c_{y}}'
  \end{pmatrix} = \pm \sqrt{\frac{{r_{x}}^{2}\ {r_{y}}^{2} - {r_{x}}^{2}\left( {y_{1}}' \right)^{2} - {r_{y}}^{2}\left( {x_{1}}' \right)^{2}}{{r_{x}}^{2}\left( {y_{1}}' \right)^{2} + {r_{y}}^{2}\left( {x_{1}}' \right)^{2}}}\begin{pmatrix}
  \frac{r_{x}\ {y_{1}}'}{r_{y}} \\
  {- \frac{r_{y}\ {x_{1}}'}{r_{x}}}
  \end{pmatrix}`$ | (eq. 5.2) |

  where the + sign is chosen if `f`<sub>`A`</sub> ≠ `f`<sub>`S`</sub>, and the − sign is chosen if `f`<sub>`A`</sub> = `f`<sub>`S`</sub>.

- *Step 3: Compute* (`c`<sub>`x`</sub>, `c`<sub>`y`</sub>) *from* (`c`<sub>`x`</sub>′, `c`<sub>`y`</sub>′)

  |                                     |           |
  |-------------------------------------|-----------|
  | $`\begin{pmatrix}                   
   c_{x} \\                             
   c_{y}                                
   \end{pmatrix} = \begin{pmatrix}      
   {cos\varphi} & {- sin\varphi} \\     
   {sin\varphi} & {cos\varphi}          
   \end{pmatrix} \cdot \begin{pmatrix}  
   {c_{x}}^{'} \\                       
   {c_{y}}^{'}                          
   \end{pmatrix} + \begin{pmatrix}      
   \frac{x_{1} + x_{2}}{2} \\           
   \frac{y_{1} + y_{2}}{2}              
   \end{pmatrix}`$                      | (eq. 5.3) |

- *Step 4: Compute* `θ`<sub>1</sub> and Δ`θ`

  In general, the angle between two vectors (`u`<sub>`x`</sub>, `u`<sub>`y`</sub>) and (`v`<sub>`x`</sub>, `v`<sub>`y`</sub>) can be computed as

  |  |  |
  |----|----|
  | $`\angle\begin{pmatrix}
  \overset{\rightharpoonup}{u} & , & \overset{\rightharpoonup}{v}
  \end{pmatrix} = \pm arccos\left( \frac{\overset{\rightharpoonup}{u} \cdot \overset{\rightharpoonup}{v}}{\left( \overset{\rightharpoonup}{u} \right)~\left( \overset{\rightharpoonup}{v} \right)} \right)`$ | (eq. 5.4) |

  where the ± sign appearing here is the sign of `u`<sub>`x`</sub> `v`<sub>`y`</sub> − `u`<sub>`y`</sub> `v`<sub>`x`</sub>.

  This angle function can be used to express `θ`<sub>1</sub> and Δ`θ` as follows:

  |                                             |           |
  |---------------------------------------------|-----------|
  | $`\theta_{1} = \angle\begin{pmatrix}        
   \begin{pmatrix}                              
   1 \\                                         
   0                                            
   \end{pmatrix} & , & \begin{pmatrix}          
   \frac{{x_{1}}' - {c_{x}}'}{r_{x}} \\         
   \frac{{y_{1}}' - {c_{y}}'}{r_{y}}            
   \end{pmatrix}                                
   \end{pmatrix}`$                              | (eq. 5.5) |
  | $`\Delta\theta \equiv \angle\begin{pmatrix} 
   \begin{pmatrix}                              
   \frac{{x_{1}}' - {c_{x}}'}{r_{x}} \\         
   \frac{{y_{1}}' - {c_{y}}'}{r_{y}}            
   \end{pmatrix} & , & \begin{pmatrix}          
   \frac{{- x_{1}}' - {c_{x}}'}{r_{x}} \\       
   \frac{{- y_{1}}' - {c_{y}}'}{r_{y}}          
   \end{pmatrix}                                
   \end{pmatrix}~mod\ 360{^\circ}`$             | (eq. 5.6) |

  where Δ`θ` is fixed in the range −360° \< Δ`θ` \< 360° such that:

  if `f`<sub>`S`</sub> = 0, then Δ`θ` \< 0,

  else if `f`<sub>`S`</sub> = 1, then Δ`θ` \> 0.

  In other words, if `f`<sub>`S`</sub> = 0 and the right side of (eq. 5.6) is greater than 0, then subtract 360°, whereas if `f`<sub>`S`</sub> = 1 and the right side of (eq. 5.6) is less than 0, then add 360°. In all other cases leave it as is.

### B.2.5. Correction of out-of-range radii[](#ArcCorrectionOutOfRangeRadii)

This section describes the mathematical adjustments required for out-of-range `r`<sub>`x`</sub> and `r`<sub>`y`</sub>, as described in the [Path implementation notes](paths.md#ArcOutOfRangeParameters). Algorithmically these adjustments consist of the following steps:

- *Step 1: Ensure radii are non-zero*

  If `r`<sub>`x`</sub> = 0 or `r`<sub>`y`</sub> = 0, then treat this as a straight line from (`x`<sub>1</sub>, `y`<sub>1</sub>) to (`x`<sub>2</sub>, `y`<sub>2</sub>) and stop. Otherwise,

- *Step 2: Ensure radii are positive*

  Take the absolute value of `r`<sub>`x`</sub> and `r`<sub>`y`</sub>:

  |                                                       |           |
  |-------------------------------------------------------|-----------|
  | $`\begin{matrix}                                      
   \left. r_{x}\leftarrow\left( r_{x} \right) \right. \\  
    \\                                                    
   \left. r_{y}\leftarrow\left( r_{y} \right) \right.     
   \end{matrix}`$                                         | (eq. 6.1) |

- *Step 3: Ensure radii are large enough*

  Using the primed coordinate values of equation (eq. 5.1), compute

  |  |  |
  |----|----|
  | $`\Lambda = \frac{\left( {x_{1}}' \right)^{2}}{{r_{x}}^{2}} + \frac{\left( {y_{1}}' \right)^{2}}{{r_{y}}^{2}}`$ | (eq. 6.2) |

  If the result of the above equation is less than or equal to 1, then no further change need be made to `r`<sub>`x`</sub> and `r`<sub>`y`</sub>. If the result of the above equation is greater than 1, then make the replacements

  |                                                       |           |
  |-------------------------------------------------------|-----------|
  | $`\begin{matrix}                                      
   \left. r_{x}\leftarrow\sqrt{\Lambda}~r_{x} \right. \\  
    \\                                                    
   \left. r_{y}\leftarrow\sqrt{\Lambda}~r_{y} \right.     
   \end{matrix}`$                                         | (eq. 6.3) |

- *Step 4: Proceed with computations*

  Proceed with the remaining elliptical arc computations, such as those in the [Conversion from endpoint to center parameterization](#ArcConversionEndpointToCenter) algorithm. Note: As a consequence of the radii corrections in this section, the equation (5.2) for the center of the ellipse always has at least one solution (i.e. the radicand is never negative). In the case that the radii are scaled up using equation (eq. 6.3), the radicand of (eq. 5.2) is zero and there is exactly one solution for the center of the ellipse.

## B.3. Notes on generating high-precision geometry[](#NumericPrecisionImplementationNotes)

This section is informative.

The [real number precision](types.md#Precision) of SVG is single-precision. [conforming SVG generators](conform.md#ConformingSVGGenerators) handling technical data where expression of information exceeding single precision is desired, such as maps and technical drawings, are encouraged to follow the process outlined in this section to ensure consistent display in [conforming SVG viewers](conform.md#ConformingSVGViewers).

Presentation with an effective precision higher than single-precision may be obtained by taking advantage of the fact that at least double-precision floating point must be used when generating a CTM (See CTM generation processing in the [Conforming SVG Viewers](conform.md#ConformingSVGViewers) section). The steps for generating content that takes advantage of this are:

1.  Split content into tiles such that the number of significant digits required to position and size each object within a tile is within the range of single precision floats. Besides, in this description, the coordinate system which the original content has originally will be called source space.
2.  Generate a coordinate transformation matrix per tile to transform from source space to tile space, where tile space is a coordinate system with origin `(0,0)` at the top left of the tile. Each element of the transformation matrix must be within the range of single precision.
3.  Transform the contents of each tile from source space to tile space using the generated coordinate transformation matrix. The result is that the parameters of each object can now be expressed with significant digits within the range of single precision floats.
4.  For each tile, generate an inverse transformation matrix for the conversion of tile space to source space. This is used as a [transform](coords.md#TransformProperty) attribute of the element for the tile of the next step.
5.  Arrange each tile as a separate user coordinate system in SVG. For example, the tiles may be expressed a ‘[g](struct.md#GElement)’ elements with an [transform](coords.md#TransformProperty) attribute having the transformation matrix generated by the previous step. And the split graphics generated by the third step will be placed as children of it.

| Before Splitting |       | After Splitting |
|----|----|----|
| ![Example Before splitting](https://www.w3.org/TR/SVG2/images/conform/betterPrecisionTiling3.png) |       | ![Example After Splitting](https://www.w3.org/TR/SVG2/images/conform/betterPrecisionTiling4.png) |

Example Splitting vector graphics bigger than a tile

<table>
<caption>Example Improving Significant Digits</caption>
<thead>
<tr>
<th>Step 1 : Splitting content</th>
<th>     </th>
<th>Step 5 : Arranging tiles with smaller effective digits and appropriate translate</th>
</tr>
</thead>
<tbody>
<tr>
<td><img src="https://www.w3.org/TR/SVG2/images/conform/betterPrecisionTiling1.png" alt="Example Split content into tiles" /></td>
<td>     </td>
<td><img src="https://www.w3.org/TR/SVG2/images/conform/betterPrecisionTiling2.png" alt="Example Translate and assign split contents" /></td>
</tr>
<tr>
<td colspan="3">This example provides the significant figure of eight digits using tiles with the user coordinate system of seven digits.</td>
</tr>
</tbody>
</table>
