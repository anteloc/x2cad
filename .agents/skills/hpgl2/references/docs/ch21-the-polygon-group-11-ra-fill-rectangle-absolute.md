# RA, Fill Rectangle Absolute

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 183-186.

<!-- PDF page 183 -->

This command defines and fills a rectangle using absolute
coordinates. Use RA to fill rectangular shapes in drawings.
(To outline a rectangle using absolute coordinates, use the
EA command.)

          RA X,Y[;]

    Parameter         Format          Functional Range      Default

    X,Y coordinates   current units   -2^30 to 2^30 - 1       no default

The RA command defines and fills a rectangle using the current pen,
the current line and fill types, and absolute X,Y coordinates. The RA
command includes an automatic pen down. When the command
operation is complete, the original pen location and up/down status
are restored.

-    X,Y Coordinates — Specify the corner of the rectangle that is
      diagonally opposite from the current pen location (the starting
      point of the rectangle). Coordinates are interpreted in current
      units: as user-units when scaling is on; as plotter units when
      scaling is off.

Note     The following illustration shows the current pen location in the
lower-left corner and the command’s X,Y coordinates in the
upper-right corner. Depending on the X,Y coordinates used,
these points can be in any two diagonally opposite corners.

Figure 21-22Fill Rectangle Absolute
<!-- PDF page 184 -->

The only difference between the RA command and the EA (Edge
Rectangle Absolute) command is that the RA command produces
a filled rectangle, and EA, an outlined one.

The RA command clears the polygon buffer and then uses it to define
the rectangle before drawing. Refer to “Using the Polygon Buffer”
earlier in this chapter.

The following example uses RA with three different fill types to create
rectangles such as those you might use in a bar chart. The rectangles
in the right bar are edged using the EA command. (For more
information about fill types, refer to the FT command description in
Chapter 22.)

Table 21-22 Example: Using the RA Command with Different
              Fill Types

 <Esc>E                   Reset the printer.

 <Esc>%0B                 Enter HP-GL/2 mode.

 IN;                  Initialize HP-GL/2 mode.

 SP1;                 Select pen number 1. Even though there is no
                      physical pen, the SP command must be used
                      to enable printing.

 PA400,400;           Enter absolute plotting mode and move to
 RA800,1200;          (400,400). Draw a rectangle with (400,400) as
                      the lower left corner and (800,1200) as the
                      upper right corner.

 PA400,1200;FT3,      Move the pen to (400,1200), select fill type 3
 50;RA800,1600;       (parallel lines) with a 50 plu space between
                      lines, and draw a rectangle with (400,1200)
                      as the lower left corner and (800,1600) as
                      the upper right corner.

 PA400,1600;FT4;      Move to (400,1600) and specify fill type 4
 RA800,2000;          (cross-hatching). Draw a rectangle with a
                      lower left corner of (400,1600) and an upper
                      right corner of (800,2000).

 PA1200,400;FT;       Move to location (1200,400) and select the
 RA1600,1200;         default fill type (solid black). Fill and edge a
 EA1600,1200;         rectangle using (1200,400) as the lower left
                      corner and (1600,1200) as the upper right
                      corner.
<!-- PDF page 185 -->

Table 21-22 Example: Using the RA Command with Different
Fill Types (continued)

PA1200,1200;FT3     Move to absolute position (1200,1200) and
,                   select fill type 3, with a 50 plu distance
50;RA1600,1600;     between each line. Draw a rectangle with
EA1600,1600;        (1200,1200) as the lower left corner and
      (1600,1600) as the upper right. Using the
      default line type, edge the rectangle just
      drawn.

PA1200,1600;FT4     Move to (1200,1600) and select the
; RA1600,2000;      cross-hatch pattern fill type. Draw a rectangle
EA1600,2000;        with the current pen location as one corner
      and (1600,2000) as the opposite corner.
<Esc>%0A                Enter the PCL mode.

<Esc>E                  Send a reset to end the job and eject the page.

Figure 21-23

Table 21-23

Related Commands                Group
EA, Edge Rectangle Absolute     The Polygon Group

EP, Edge Polygon

ER, Edge Rectangle Relative

FP, Fill Polygon

RR, Fill Rectangle Relative
<!-- PDF page 186 -->

Table 21-23 (continued)

 FT, Fill Type                         The Line and Fill Attributes Group
 LT, Line Type

 RF, Raster Fill Definition
