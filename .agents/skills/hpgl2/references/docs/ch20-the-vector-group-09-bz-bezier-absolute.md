# BZ, Bezier Absolute

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 114-116.

<!-- PDF page 114 -->

This command draws bezier curves using absolute coordinates. The
BZ command uses the current pen position as the first control point,
and specifies the other three control points as absolute coordinates.

           BZ X1,Y1, X2,Y2,X3,Y3,...[X1,Y1, X2,Y2,X3,Y3]]

 Parameter                    Format    Functional Range      Default

 X1, Y1... (control points) current     -2^23 to 2^23 - 1       no default
                            units

The BZ command uses the current pen location and three specified
control points to draw a bezier curve. After each new Bezier, the last
control point of the previous curve becomes the first control point of
the next Bezier. All curve control points are specified as absolute
coordinates.

Bezier curves are drawn with the current pen, line type, current line
attributes, and pen-state (up/down). The curve is clipped to the
hard-clip limits and the soft-clip window. Following the command
execution, the current pen position is updated to the end point of
the curve.

The BZ command is allowed in Polygon Mode. (The first chord after
PM1 is not treated as a pen-up move.)

-     X1, Y1... — Specify the location of the second (X1, Y1), third (X2,
       Y2), and fourth (X3, Y3) control points, as absolute coordinates.

Table 20-14 Example: Using the BZ Command (Bezier Absolute)
 <Esc>E                           Reset the printer.
 <Esc>%0B                         Enter HP-GL/2 mode.
 IN;                              Initialize HP-GL/2 mode.

 SP1;                             Select pen number 1. Even though
                                  there is no physical pen, the SP
                                  command must be used to enable
                                  printing.
<!-- PDF page 115 -->

Table 20-14 Example: Using the BZ Command (Bezier Absolute)

PA1016,5080;             Specify the absolute point
(1016,5080) as the starting location.

PR;PD;                   Specify relative plotting and pen
down.

BZ1016,8128,5588,5080,

4572,7112,4064,8128,

7112,7620,7112,2032;     Draw a Bezier using the current
position (1016,5080) as the first
control point. The specified control
points for the first curve are
(1016,8128), (5588,5080), and
(4572,7112). The second curve uses
the last control point of the previous
curve as the first control point
(4572,7112). The other three control
points for the second curve are
(4064,8128), (7112,7620), and
(7112,2032).
<Esc>%0A                 Enter the PCL mode.
<Esc>E                   Send a reset to end the job and eject
the page.
<!-- PDF page 116 -->

Figure 20-14

Table 20-15

 Related Commands               Group

 AA, Arc Absolute               The Vector Group

 BR, Bezier Relative

 AR, Arc Relative

 AT, Absolute Arc Three Point
 CI, Circle

 RT, Relative Arc Three Point

 LA, Line Attributes            The Line and Fill Attributes Group

 LT, Line Type

 PW, Pen Width
