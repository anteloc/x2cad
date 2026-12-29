# ER, Edge Rectangle Relative

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 167-170.

<!-- PDF page 167 -->

This command defines and outlines a rectangle using relative
coordinates. Use ER when drawing charts or schematic diagrams
that require rectangles.

          ER X,Y[;]

    Parameter         Format      Functional Range           Default

    X,Y increments    current     -2^30 to 2^30 - 1            no default
                      units

The ER command defines and edges a rectangle using relative
coordinates and the current pen, line type, and line attributes. The
ER command includes an automatic pen down. When the command
operation is complete, the original pen location and up/down status
are restored.

-    X,Y Increments — Specify the opposite corner of the rectangle
      from the current pen location. The current pen location is the
      starting point of the rectangle. Increments are interpreted in
      current units: as user-units when scaling is on; as plotter units
      when scaling is off.

Note    The following illustration shows the current pen location in the lower
left corner and the command’s X,Y increment location in the upper
right corner. When drawing a rectangle, these points can be in any
two diagonally opposite corners.
<!-- PDF page 168 -->

Figure 21-15Edge Relative Rectangle Command

The only difference between the ER command and the RR (Fill
Relative Rectangle) command is that the ER command produces
an outlined rectangle, and RR, a filled one.

The ER command clears the polygon buffer and then uses it to define
the rectangle before drawing. Refer to “Drawing Polygons” earlier in
this chapter for more information.

The following example uses relative coordinates to draw the same
image shown in the EA command example. Compare this example
with the EA example to understand the differences between the
coordinates used.

Table 21-12 Example: Using ER to Draw Rectangles

 <Esc>E                     Reset the printer.

 <Esc>%0B                   Enter HP-GL/2 mode.

 IN;                    Initialize HP-GL/2 mode.
 SP1;                   Select pen number 1. The SP command
                        must be used to enable printing.

 SC0,150,0,150,1;       Specify user scaling, with P1 being (0,0)
                        and P2 (150,150); the “1” indicates
                        isotropic scaling.
<!-- PDF page 169 -->

Table 21-12 Example: Using ER to Draw Rectangles (continued)

PA75,105;ER40,25;      Enter absolute plotting mode and move
to (75,105). Draw a rectangle using the
current pen location as the lower left corner
and a point (40,25) user-units away as the
upper right corner.
PR20,0;PD0,-10;        Specify relative plotting and move the pen
20 user-units to the right. Place the pen
down and draw a line to a point 10
user-units down.
PD-30,0,0,-5;          With the pen down, move 30 user-units to
the left and 5 units down.

PU-20,0;ER40,-25;      Lift the pen and move 20 user-units to the
left, then draw the outline of a rectangle
with the current pen location as one corner
and a point (40,-25) user-units away as
the opposite corner.

PU50,5;PD30,0, 0,-5;   Lift the pen and move 50 user-units to the
right and 5 units up. Place the pen down
and draw a line 30 user-units to the right,
then 5 units down.

PU20,0;ER-40,-25;      Lift the pen and move 20 user-units to
the right. Draw a rectangle from that point,
with the current pen location being one
corner and the opposite corner being 40
user-units to the left and 25 units down.

<Esc>%0A                   Enter the PCL mode.

<Esc>E                     Send a reset to end the job and eject the
page.
<!-- PDF page 170 -->

Figure 21-16

Table 21-13

 Related Commands              Group

 EA, Edge Rectangle Absolute   The Polygon Group

 EP, Edge Polygon

 FP, Fill Polygon

 RA, Fill Rectangle Absolute

 RR, Fill Rectangle Relative

 LA, Line Attributes           The Line and Fill Attributes Group

 LT, Line Type

 PW, Pen Width
