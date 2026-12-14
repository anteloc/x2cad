# RR, Fill Rectangle Relative

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 186-189.

<!-- PDF page 186 -->

This command defines and fills a rectangle using relative coordinates.
Use RR to fill rectangular shapes in drawings. (To outline a rectangle
using relative coordinates, use the ER command.)

          RR X,Y[;]

    Parameter          Format            Functional Range       Default

    X,Y increments     current units     -2^30 to 2^30 - 1        no
                                                                default

The RR command defines and fills a rectangle using the current pen,
the current line and fill types, and relative coordinates. The RR
command includes an automatic pen down. After the command is
executed, the original pen location and up/down status are restored.

-    X,Y Increments — Specify the corner of the rectangle that is
      diagonally opposite from the current pen location, which is the
      starting point of the rectangle. Coordinates are interpreted in
      current units: as user-units when scaling is on; as plotter units
      when scaling is off.

Note         The following illustration shows the current pen location in the
lower-left corner and the command’s X,Y increments in the
upper-right corner. However, these points can be in any two
opposite corners depending on the coordinates used.
<!-- PDF page 187 -->

Figure 21-24Fill Rectangle Relative

The only difference between the RR command and the ER (Edge
Relative Rectangle) command is that the RR command produces
a filled rectangle, and ER, an outlined one.

The RR command clears the polygon buffer and then uses it to define
the rectangle before drawing. A rectangle requires enough buffer
space to hold five points.

The following example uses RR with three different fill types (refer to
the FT command description) to create rectangles such as those you
might use in a bar chart. The rectangles in the right bar are edged
using the ER command.

Table 21-24 Example: Using the RR Command with Different
Fill Types

<Esc>E                   Reset the printer.

<Esc>%0B                 Enter HP-GL/2 mode.

IN;                  Initialize HP-GL/2 mode.

SP1;                 Select pen number 1. Even though there is no
       physical pen, the SP command must be used to
       enable printing.

PA400,400;           Specify absolute plotting and move to location
RR400,800;           (400,400). Fill a rectangle with the default fill
       (black), with (400,400) as the lower left corner
       and the upper right corner 400 plu to the right
       and 800 plu up from there.
<!-- PDF page 188 -->

Table 21-24 Example: Using the RR Command with Different
              Fill Types (continued)

 PR0,800;FT3,50;   Enter the relative plotting mode and move
 RR400,400;        800 plu in the Y direction and select fill type 3
                   (parallel lines). Draw a rectangle using the
                   current pen location as the lower left corner;
                   the upper right corner is 400 plu to the right
                   and 400 plu up from the lower left corner.

 PR0,400;FT4;      Move 400 plu up and select fill type 4 (cross-
 RR400,400;        hatching). Draw a rectangle using the current
                   pen position as the lower left corner and a point
                   400 plu to the right and 400 plu up as the upper
                   right corner.
 PA1200,400;FT;    Move to absolute location (1200,400) and
 RR400,800;        select the default fill type (solid black). Draw
 ER400,800;        and edge a rectangle that begins at the current
                   pen position and extends 400 plu to the right,
                   then 800 plu up from there.

 PR0,800;FT3,50;   Move 800 plu up from the current position
 RR400,400;        and select fill type 3 (parallel lines), with 50 plu
 ER400,400;        between each line. Draw a rectangle using the
                   current pen location as the lower left corner and
                   a point 400 plu up and 400 plu to the right as
                   the upper right corner. Edge the rectangle.

 PR0,400;FT4;      Move 400 plu up from the current pen position.
 RR400,400;        Select fill type 4 (cross-hatching). Draw a
 ER400,400;        rectangle using the current pen location as
                   the lower left corner, the right corner being
                   (400,400) relative plotter units away.

 <Esc>%0A              Enter the PCL mode.

 <Esc>E                Send a reset to end the job and eject the page.
<!-- PDF page 189 -->

Figure 21-25

Table 21-25

 Related Commands                   Group

 EA, Edge Rectangle Absolute        The Polygon Group

 EP, Edge Polygon

 ER, Edge Rectangle Relative

 FP, Fill Polygon

 RA, Fill Rectangle Absolute
