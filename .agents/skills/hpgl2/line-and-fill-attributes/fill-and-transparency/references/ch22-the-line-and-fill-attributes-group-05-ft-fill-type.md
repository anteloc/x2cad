# FT, Fill Type

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 205-211.

<!-- PDF page 205 -->

This command selects the shading pattern used to fill polygons (FP),
rectangles (RA or RR), wedges (WG), or characters (CF). Use FT to
enhance drawings using solid fill, shaded fill, parallel lines (hatching),
cross-hatch, patterned (raster) fill, or PCL user-defined patterns.

            FT fill type[,option1[,option2;]]

or

            FT [;]

    Parameter                Format       Functional Range         Default

    fill type                clamped      1—4, 10, 11, 21, 22      1
                             integer

    option1, option2         clamped      type dependent*          type
                             real                                  dependent*

*Refer to the table following the parameter descriptions.

There are eight forms of fill types as shown above. The type
parameter tells the printer which form you are using. If the fill type is
specified, but the option1 and/or option2 parameter is omitted, values
previously given for the specified fill type are assumed, or the defaults
are assumed if none have been specified.

-     No Parameters — Defaults all FT parameters and sets the fill
       type to solid fill. Equivalent to (FT1).
-     Type — Selects the fill pattern. The table below lists the
       parameter values and corresponding fill types.
- Option1, Option2 — The definition of these optional parameters
   depends on the type of fill selected. The following table lists the
   options available for each fill type.
Table 22-5

Fill Type            Description           Option1              Option2

1 and 2              solid black           ignored              ignored

3                    hatching (parallel    spacing of lines     angle of lines
                     lines)
<!-- PDF page 206 -->

Table 22-5     (continued)

 4            cross-hatch            spacing of lines    angle of lines
 10           shading                shading level       ignored

 11           HP-GL/2                raster-fill index   ignored
              user-defined

 21           PCL cross-hatch        pattern type        ignored
              patterns

 22           PCL user-defined       pattern ID          ignored

For fill types 3 and 4, the option1 parameter specifies the distance
between the lines in the fill. This distance is specified in current units
measured along the X-axis. Option1 must be a positive number (if
zero, then 1% of the diagonal distance from P1 to P2 is used).
The default spacing is 1% of the diagonal distance from P1 to P2.
Subsequent changes in the P1/P2 locations affect this distance only
if the spacing is defined in user-units (an SC command is in effect).

For fill types 3 and 4, the option2 parameter specifies an angle,
in degrees, for the lines of the fill. This angle is a positive angle
referenced from the positive plotter-unit X-axis, as shown in the
following illustration (0 and 180 are horizontal; 90 and 270 are
vertical). The first set of lines for cross-hatched fill are drawn at
the specified angle and the next set are drawn at that angle plus
90 degrees.

Note           A positive angle is an angle rotated from the +X-axis to the +Y-axis
as shown below. A negative angle of rotation is in the direction of
the +X-axis to the –Y-axis.

Figure 22-6 Positive Angle of Rotation
<!-- PDF page 207 -->

Note   The relationship of the +X-axis to the +Y-axis (and the -Y-axis) can be
       changed as a result of scaling point or scaling factor changes, thus
       changing the direction of a positive (and negative) angle of rotation.

       Types 3 and 4 use the current pen and line type defined by the Line
       Type, Pen Width, and Line Attribute commands.

       If the spacing between lines is defined in plotter units (no Scale
       command used), turning scaling on or changing the locations of P1
       and P2 has no affect on the spacing. If, however, the spacing is
       defined in user-units, the spacing fluctuates with changes in the
       location of P1 and P2 (the Xmin,Ymin and Xmax,Ymax points if scaling
       is isotropic) or subsequent scaling command changes. Turning off
       scaling causes the spacing to be frozen in the plotter-unit equivalent
       of the current user-unit value. If the spacing is a percentage of the
       diagonal distance from P1 to P2, the percentage is maintained and
       spacing fluctuates with changes to P1 and P2 (the Xmin,Ymin and
       Xmax,Ymax points if scaling is isotropic).

Note   The end points of HP-GL/2 hatching fills are drawn with the current
       line cap. Lines are not clipped to the polygon.

       For fill type 10, the option1 parameter specifies the level of shading.
       The level is specified as a percentage from 0 to 100. The following
       illustration shows the available shading patterns.
<!-- PDF page 208 -->

Figure 22-7 HP-Defined Shading Patterns

> Transcription of Figure 22-7 (read from the page image, PDF page 208). The shading level (FT10 option1, 0 to 100 percent) selects
> one of eight patterns by range: 1-2%, 3-10%, 11-20%, 21-35%, 36-55%, 56-80%, 81-99%, 100% (solid).

For fill type 11, the option1 parameter selects the corresponding
HP-GL/2 user-defined raster fill using the index number specified in
the RF command. Refer to the Raster Fill Definition (RF) command
for more information about creating user-defined fill types. If you have
not issued an RF command, the printer uses solid fill.

Figure 22-8 HP-GL/2 User-Defined Pattern
<!-- PDF page 209 -->

For fill type 21, the option1 parameter selects one of the six
predefined PCL cross-hatch patterns using a value between 1 and 6.
The following illustration shows the six different PCL cross-hatch
patterns, and their corresponding parameter numbers.

Figure 22-9 PCL Cross-Hatch Patterns

> Transcription of Figure 22-9 (read from the page image, PDF page 209). PCL cross-hatch pattern numbers (FT21 option1, SV21 option1):
> 1 = horizontal lines, 2 = vertical lines, 3 = diagonal lines rising to the right (/), 4 = diagonal lines falling to the right (\),
> 5 = square grid (horizontal plus vertical lines), 6 = diagonal cross-hatch.

For fill type 22, the optional parameter selects the corresponding
PCL user-defined pattern specified by way of the <Esc>*c#W command.
Option1 specifies the pattern associated with the user-defined fill
pattern. Option2 is ignored if present. See “User-Defined Pattern
Graphics” in Chapter 13 for a discussion of PCL user-defined
patterns.

Table 22-6   Example: Using the FT Command

<Esc>E                     Reset the printer.

<Esc>%0B                   Enter HP-GL/2 mode.

IN;                    Initialize HP-GL/2 mode.

SP1;                   Select pen number 1. Even though there is
no physical pen, the SP command must be
used to enable printing.
<!-- PDF page 210 -->

Table 22-6     Example: Using the FT Command (continued)

 PA2000,2000;          Specify absolute plotting and move to
                       location (2000,2000).
 FT;RR2500,300;        Select the default fill type (solid black); fill
 ER2500,300;           a rectangle using solid black fill, with the
                       lower left corner being the current pen
                       location and the upper right corner a point
                       2500 plu to the right and 300 plu up; edge
                       the rectangle that was just filled.

 PR0,300;FT3,80,30     Specify relative plotting and move the
 ; RR2500,300;         pen up 300 plu; select fill type number 3
                       (parallel lines), with 80 plu between each
                       line, with each line tipped 30×; fill a
                       rectangle with the just-specified fill, using
                       the rectangle bounded at the lower left
                       corner by current the pen location and a
                       point 2500 X-units and 300 Y-units away
                       as the upper right corner.

 PR0,300;FT10,36;      Move the pen position up 300 plu; specify
 RR2500,300;           the fill type as 36% shading; fill a rectangle
 ER2500,300;           with 36% shading, with the lower left corner
                       being the current pen location and the
                       upper right corner 2500 plu to the right
                       and 300 plu up from there; edge the outline
                       of the same rectangle.

 <Esc>%0A                  Enter the PCL mode.

 <Esc>E                    Send a reset to end the job and eject the
                       page.

Figure 22-10
<!-- PDF page 211 -->

Table 22-7

 Related Commands                Group

 LA, Line Attributes             The Line and Fill Attributes Group
 LT,Line Type

 PW,Pen Width

 RF,Raster Fill Definition

 FP, Fill Polygon                The Polygon Group

 RA, Fill Rectangle
 Absolute

 RR, Fill Rectangle Relative

 WG, Fill Wedge
 CF, Character Fill Mode         The Character Group

 SV, Screened Vectors            The Line and Fill Attributes Group
