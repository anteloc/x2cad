# CF, Character Fill Mode

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 264-267.

<!-- PDF page 264 -->

The Character Fill Mode command specifies the way scalable fonts
are filled and edged; bitmap and Stick fonts cannot be edged and
can be filled only with raster fill, shading, or PCL cross-hatch
patterns. Scalable characters may be filled with any of the fill patterns
specified by the FT command (shading, hatching, cross-hatch, and
user-defined raster fill patterns).

         CF fill mode[,edge pen[;] ]

or

         CF [;]

Parameter         Format        Functional Range       Default

fill mode         clamped       0, 1, 2, or 3          0 (solid fill)
                  integer

edge pen          integer       -2^30 to 2^30 - 1      0 (no edging)

-   No Parameters— Defaults characters to solid fill with no edging.
     Equivalent to CF0,0.
<!-- PDF page 265 -->

-  Fill mode— Specifies how the printer renders filled characters
according to the following parameter values.
• 0— Specifies solid fill using the current pen and edging with
  the specified pen (or current pen if the edge pen parameter is
  not specified).
• 1— Specifies edging with the specified pen (or current pen if
  the edge pen parameter is not specified). Characters are filled
  only if they cannot be edged (bitmap or stick characters), using
  the edge pen.
• 2— Specifies filled characters using the current fill type (refer
  to the FT command in Chapter 20, The Line and Fill
  Characteristics Group). The currently selected pen is used.
  Characters are not edged. If the edge pen parameter is
  specified, it is ignored.
• 3— Specifies filled characters using the current fill type (refer
  to the FT command in Chapter 20, The Line and Fill
  Characteristics Group). The currently selected pen is used.
  Characters are edged with the specified pen (or current pen if
  the edge pen parameter is not specified).
-  Edge pen— For characters that are to be edged, this parameter
indicates the pen that is used to edge the character (black or
white).
-  0—No edging.
-  1—Black edging. The outline pen width is not selectable, but
varies in thickness in proportion to the point size of the font.
Note that the Absolute Direction (DI) and Relative Direction (DR)
commands do not cause rotation of fill patterns. Fill patterns remain
fixed with respect to the current coordinate system. The CF command
remains in effect until another CF command is executed, or the printer
is initialized or set to default conditions.

Note   The edge pen width is not specifiable; its thickness automatically
increases in proportion with the point size.
<!-- PDF page 266 -->

The thickness of fill lines for hatching and cross hatch is selected
using the PW (Pen Width) command. Due to the way hatching and
cross-hatch lines are drawn, they may extend beyond the character
outline by up to 1/2 of the current pen width. When using a small pen
width and specifying a black edge pen, the edging covers up hatching
lines that extend outside the character outline. However, as the pen
width increases, the edge pen may not be wide enough to
compensate for this, resulting in a fill that overlaps the character
edges. To ensure that the character fill looks correct when using
hatching patterns, use a narrow pen width, especially for small point
sizes (see illustration below).

Figure 23-10Character Fill Overflowing

Table 23-8    Example: Using the CF Command
<Esc>E                Reset the printer.
<Esc>%0B              Enter HP-GL/2 mode.

IN;                   Initialize HP-GL/2 mode.

SP1;                  Select pen number 1 (black).
SD1,21,2,1,4,140,     Specify a 140-point Univers Bold font and
5,0,6,3,7,4148;SS;    select it for printing.

PA1000,3000;DT*;      Specify absolute plotting and move to
                      (1000,3000); specify (*) as the label
                      terminator.

FT3,50,45;            Specify a hatching fill type with 50 plotter units
                      between each line, with the lines set at a 45°
                      angle.

CF1,1;LBA*;           Select character fill mode 1 (edge) and edge
                      with pen number 1 (black); print the letter “A”.

PR127,0;              Move the pen position 127 plu to the right.
<!-- PDF page 267 -->

Table 23-8      Example: Using the CF Command (continued)

PW.1;CF3,1;LBB*;       Set the pen width to .1 mm; select character
fill mode 3 (fill & edge) and edge with pen
number 1 (black); print the letter “B”.
PW.5;LBC*;             Set the pen width to .5 mm to change the
thickness of the fill lines; print the letter “C”.
<Esc>%0A               Enter the PCL mode.
<Esc>E                 Send a reset to end the job and eject the
page.

Figure 23-11

Table 23-9

Related Commands                   Groups

DI, Absolute Direction             The Character Group

DR, Relative Direction

SB, Scalable or Bitmap Fonts

FT, Fill Type                      The Line and Fill
            Characteristics Group
