# BR, Bezier Relative

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 111-113.

<!-- PDF page 111 -->

BZ, Bezier Absolute

CI, Circle
RT, Relative Arc Three Point

LA, Line Attributes                 The Line and Fill Attributes Group

LT, Line Type

PW,Pen Width

BR, Bezier Relative
This command draws bezier curves using relative coordinates. This
command uses the current pen position as the first control point, and
specifies the other three control points as relative increments from the
first point.

        BR X1,Y1, X2,Y2,X3,Y3,...[X1,Y1, X2,Y2,X3,Y3]]

Parameter                   Format      Functional Range Default

X1, Y1... (control points) current      -2^23 to 2^23 - 1        no default
                           units

The BR command uses the current pen location and three specified
control points to draw a bezier curve. After each new Bezier, the last
control point of the previous curve becomes the first control point of
the next Bezier. All curve control points are relative to the first control
point of that curve. For example, points 1, 2, and 3 of the example are
relative to the starting point, while points 4, 5, and 6 are relative to
point 3.
<!-- PDF page 112 -->

Bezier curves are drawn with the current pen, line type, current line
attributes, and pen-state (up/down). The curve is clipped to the
hard-clip limits and the soft-clip window. Following the command
execution, the current pen position is updated to the end point of
the curve.

The BR command is allowed in Polygon Mode. (The first chord after
PM1 is not treated as a pen-up move.)

-     X1, Y1... — Specify the location of the second (X1, Y1), third
       (X2, Y2), and fourth (X3, Y3) control points, in relative increments
       (relative to the first control point).

Table 20-12 Example: Using the BR Command (Bezier Relative)
 <Esc>E                         Reset the printer.
 <Esc>%0B                       Enter HP-GL/2 mode.

 IN;                            Initialize HP-GL/2 mode.

 SP1;                           Select pen number 1. Even though
                                there is no physical pen, the SP
                                command must be used to enable
                                printing.

 PA1016,5080;                   Specify the absolute point (1016,5080)
                                as the starting location.

 PR;PD;                         Specify relative plotting and pen down.

 BR0,3048,4572,0,               Draw a Bezier using the current position
 3556,2032,-508,1016,           (1016,5080) as the first control point.
 2540,508,2540,-5080;           The specified control points for the first
                                curve are (0,3048), (4572,0), and
                                (3556,2032). The second curve uses
                                the last control point of the previous
                                curve as the first control point
                                (3556,2032). The other three control
                                points for the second curve are
                                (-508,1016), (2540,508), and
                                (2540,-5080).
 <Esc>%0A                       Enter the PCL mode.
 <Esc>E                         Send a reset to end the job and eject
                                the page.
<!-- PDF page 113 -->

     Figure 20-13

     Table 20-13

     Related Commands               Group

     AA, Arc Absolute               The Vector Group

     BZ, Bezier Absolute

     AR, Arc Relative

     AT, Absolute Arc Three Point

     CI, Circle

     RT, Relative Arc Three Point

     LA, Line Attributes            The Line and Fill Attributes Group

     LT, Line Type
     PW, Pen Width
