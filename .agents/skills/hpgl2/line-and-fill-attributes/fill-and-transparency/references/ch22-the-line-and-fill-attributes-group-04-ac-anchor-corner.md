# AC, Anchor Corner

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 202-204.

<!-- PDF page 202 -->

This command positions the starting point of any fill pattern. Use AC
to ensure that the selected fill pattern is positioned as expected within
the figure.

          AC X,Y[;]

or

          AC [;]

    Parameter            Format     Functional Range           Default

    X,Y coordinates      current    -2^30 to 2^30 - 1            no
                         units                                 default

The ‘anchor corner’ is the point at which any fill pattern starts. Setting
the anchor corner guarantees that a corner point of the selected fill
pattern is at the specified coordinate, aligned vertically and
horizontally.

-     No Parameters — Defaults the anchor corner to the lower-left
       corner of the PCL Picture Frame (relative to the current
       coordinate system). Equivalent to (AC0,0).
-     X,Y Coordinates — The coordinate position defines the position
       of the starting point for any fill pattern.
The following example prints three adjacent squares with fill patterns
anchored at the lower-left corner of the PCL Picture Frame. The fill
pattern is continuous across each of the squares. In the set of
squares below that, each square has an anchor corner set in its
own lower-left corner. Notice how this helps distinguish between
the adjacent figures.

Table 22-3      Example: Changing the Anchor Corner

 <Esc>E                    Reset the printer.

 <Esc>%0B                  Enter HP-GL/2 mode.

 IN;                   Initialize HP-GL/2 mode.
<!-- PDF page 203 -->

Table 22-3   Example: Changing the Anchor Corner (continued)

SP1;               Select pen number 1. The SP command must
be used to enable printing.

PA3000,3000;       Specify absolute plotting and move to location
(3000,3000).

FT3,400,45;        Specify fill type number 3 (parallel lines), with
RR1000,1000;       each line 400 plu apart and set at a 45° angle;
ER1000,1000;       fill a rectangle using the current pen location
as the lower left corner, and a point 1000 plu
to the right and 1000 plu up as the upper
right corner; edge the outline of the rectangle
just filled.

PR1000,0;          Move 1000 plu to the right; select fill type
FT4,400,45;        number 4 (cross-hatch); create a rectangle
RR1000,1000;       the same size as the first one, fill it with
ER1000,1000;       cross-hatch, and edge its outline.

PR1000,0;          Move to the right another 1000 plu and create
FT3,400,45;        another rectangle of the same size, this time
RR1000,1000;       filled with pattern number 3 again.
ER1000,1000;
PA3000,1500;       Move to absolute location (3000,1500); move
AC3000,1500;       the anchor corner to location (3000,1500); fill
RR1000,1000;       a rectangle with the same dimensions as the
ER1000,1000;       previous three rectangles and edge its outline.

PA4000,1500;       Move to location (4000,1500) and specify the
AC4000,1500;       location as the anchor corner; select fill type
FT4,400,45;        number 4 (cross-hatch); fill and edge another
RR1000,1000;       rectangle.
ER1000,1000;

PA5000,1500;       Move to absolute location (5000,1500) and
AC5000,1500;       specify that location as the anchor corner;
FT3,400,45;        select fill type number 3; fill and edge another
RR1000,1000;       rectangle.
ER1000,1000;
<Esc>%0A               Enter the PCL mode.

<Esc>E                 Send a reset to end the job and eject the page.
<!-- PDF page 204 -->

Figure 22-5

Table 22-4

 Related Commands              Group

 FT, Fill Type                 The Line and Fill Attributes Group

 RF, Raster Fill Definition

 SV, Screened Vectors

 FP, Fill Polygon              The Polygon Group
 RA, Fill Rectangle Absolute

 RR, Fill Rectangle Relative

 WG, Fill Wedge
