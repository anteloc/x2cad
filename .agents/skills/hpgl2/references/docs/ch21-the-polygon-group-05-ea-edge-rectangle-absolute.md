# EA, Edge Rectangle Absolute

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 161-164.

<!-- PDF page 161 -->

This command defines and outlines a rectangle using absolute
coordinates. Use EA when drawing charts or schematic diagrams
that require rectangles.

          EA X,Y[;]

    Parameter         Format          Functional Range      Default

    X,Y coordinates   current units   -2^30 to 2^30 - 1       no default

The EA command defines and edges a rectangle using absolute
coordinates and the current pen, line type and line attributes. The
EA command performs an automatic pen down. When the command
execution is complete, the original pen location and up/down status
are restored.

-    X,Y Coordinates — Specify the opposite corner of the rectangle
      from the current pen location. The current pen location is the
      starting point of the rectangle. Coordinates are interpreted in
      current units: as user-units when scaling is on; as plotter units
      when scaling is off.

Note    The following illustration shows the current pen location in the lower
left corner and the command’s X,Y coordinates in the upper-right
corner. Depending on the coordinate values, the points can be in
any two diagonally opposite corners.
<!-- PDF page 162 -->

Figure 21-12

Note         Any line drawn along the border of the effective window causes the
line to be clipped, producing a line width one-half of the defined pen
width. For example, all the lines drawn in the above example are half
the width of the other lines since they are clipped at the window
borders.

The only difference between the EA command and the RA (Fill
Rectangle Absolute) command is that the EA command produces
an outlined rectangle, and RA, a filled one.

The EA command clears the polygon buffer and then uses it to
define the rectangle before drawing. Refer to Drawing Polygons
at the beginning of this chapter for more information.

The following example uses absolute coordinates to draw some
rectangles. The same image is drawn later using the ER command
instead. Compare this example with the ER example to understand
the differences between the coordinates used (relative vs. absolute).

Table 21-8     Example: Using EA to Draw Rectangles

 <Esc>E                         Reset the printer.

 <Esc>%0B                       Enter HP-GL/2 mode.
 IN;                        Initialize HP-GL/2 mode.
<!-- PDF page 163 -->

Table 21-8   Example: Using EA to Draw Rectangles (continued)

SP1;                     Select pen number 1. Even though
there is no physical pen, the SP
command must be used to enable
printing.
SC0,150,0,150,1;         Set up user scaling, with P1 being
(0,0) user-units and P2 being
(150,150) user-units. (Isotropic
scaling is specified.)

PA75,105; EA115,130;     Specify absolute plotting mode and
move to (75,105). Use EA to outline
the shape of a rectangle that begins
at (75,105) and has an upper right
corner of (115,130) user-units.

PA95,105;PD95,95;        Draw a line from (95,105) to (95,95).

PD65,95,65,90;           Draw a line from the current pen
location (95,95) to (65,95), and
another line from there to (65,90).

PU45,90;EA85,65;         Lift the pen and move to (45,90).
Draw the outline of a rectangle with
an upper left corner of (45,90) and
a lower right corner of (85,65).

PU95,95;PD125,           Lift the pen and move to (95,95).
95,125,90;               Lower the pen and draw a line to
(125,95), then to (125,90).

PU145,90;EA105,65;       Lift the pen and move to (145,90).
Draw the outline of a rectangle, with
the upper right corner at (145,90) and
the lower left corner at (105,65).

<Esc>%0A                     Enter the PCL mode.

<Esc>E                       Send a reset to end the job and eject
the page.
<!-- PDF page 164 -->

Figure 21-13

Table 21-9

 Related Commands              Group

 EP, Edge Polygon              The Polygon Group

 ER, Edge Rectangle Relative

 FP, Fill Polygon

 RA, Fill Rectangle Absolute

 RR, Fill Rectangle Relative

 LA, Line Attributes           The Line and Fill Attributes Group

 LT, Line Type

 PW, Pen Width
