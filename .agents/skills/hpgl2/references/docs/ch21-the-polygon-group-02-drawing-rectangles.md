# Drawing Rectangles

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 147-149.

<!-- PDF page 147 -->

You can draw a rectangle by outlining (edging) the defined area using
the Edge Rectangle Absolute (EA) or Edge Rectangle Relative (ER)
commands.

To draw a rectangle, the printer uses the current pen location for one
corner; you give the coordinates for the diagonally opposite corner.
The printer draws the rectangle defined by these two points. The
following simple command sequence uses EA to draw a rectangle.

Table 21-3

Example: Drawing Rectangles

<Esc>E                   Reset the printer.

<Esc>%0B                 Enter HP-GL/2 mode.

IN;                  Initialize HP-GL/2 mode.

SP1;                 Select pen number 1 (black). You must select a
                     pen to print HP-GL/2 images.

PA10,10;             Specify absolute plotting and move to (10,10).

EA2500,1500;         Draw the outline of a rectangle, with the lower
                     left corner being the current pen location
                     (10,10) and the upper right corner being
                     (2500,1500).

<Esc>%0A                 Enter the PCL mode.

<Esc>E                   Send a reset to end the job and eject the page.
<!-- PDF page 148 -->

Figure 21-1

The Fill Rectangle Absolute (RA) and Fill Rectangle Relative (RR)
commands, both discussed later in this chapter, fill their rectangles
with the default or current fill pattern. You may also want to edge (or
outline) the rectangle for better image definition with some fill types.
The following command sequence draws two filled rectangles: one
edged and one not.

Table 21-4    Example: Filled Rectangles

 <Esc>E                 Reset the printer.

 <Esc>%0B               Enter HP-GL/2 mode.

 IN;                Initialize HP-GL/2 mode.

 SP1;               Select pen number 1. Even though there is no
                    physical pen, the SP command must be used to
                    enable printing.

 PA0,0;             Specify absolute plotting and move to location
                    (0,0).

 FT3;               Specify fill type 3 (hatching—parallel lines).

 RR1500,1000;       Fill a rectangular shape with the currently active
                    fill pattern. The lower left corner of the rectangle
                    should be the current location (0,0), and the
                    upper right corner should be 1500 plu in the X
                    direction and 1000 plu in the Y direction from
                    the starting location.
<!-- PDF page 149 -->

Table 21-4    Example: Filled Rectangles (continued)

EP;               Draw an edge around the rectangle that was
just drawn. Since the previous RR command
leaves its definition in the polygon buffer
(1500,1000), you do not need to specify the
coordinates again.
PR2000,0;         Specify relative plotting and move the cursor
2000 plu in the X direction from the current pen
location.

FT4,100,45;       Specify fill type number 4 (cross-hatching), set
the spacing to 100 plu between fill lines, and set
the fill line angle to 45°.

RR1500,1000;      Fill a rectangle with the currently specified fill
type. Use the current pen location (0,0) as the
lower left corner of the rectangle and a point
(1500,1000) relative plu away for the upper
right corner.

<Esc>%0A              Enter the PCL mode.
<Esc>E                Send a reset to end the job and eject the page.

Figure 21-2
