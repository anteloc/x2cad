# RT, Relative Arc Three Point

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 140-144.

<!-- PDF page 140 -->

This command draws an arc segment, using relative coordinates,
from a starting point through an intermediate point to an end point.
Use RT when you know these three points of an arc.

         RT X\incr inter,Yincr inter, X\incr end\,Yincr end[,chord angle;]

 Parameter              Format            Functional Range        Default

 Xincr inter, Yincr inter current units   -2^30 to 2^30 - 1         no default

 Xincr end, Yincr end current units       -2^30 to 2^30 - 1         no default

 chord angle            clamped real      0.5° to 180°            5°

The RT command uses the current pen location and two specified
points to calculate a circle and draw the appropriate arc segment of
its circumference. The arc starts at the current pen location, using the
current pen, line type, line attributes and pen up/down status. You
specify the intermediate and end points. After drawing the arc, the
pen location remains at the end of the arc.

-  XIncr Inter, YIncr Inter — Specify the location of an intermediate
    point of the arc in relative increments (relative to the current pen
    location). The arc is drawn in a negative or positive direction, as
    necessary, so that it passes through the intermediate point
    before the end point.
-  XIncr End,YIncr End — Specify the location of the end point of the
    arc in relative increments (relative to the current pen location).
-  Chord Angle — Specifies the chord angle used to draw the arc.
    The default is a chord angle of 5°. (The Arc Absolute command
    description, earlier in this chapter, contains more information on
    chords and chord angles.)
Intermediate and end point coordinates are interpreted in current
units: as user-units when scaling is on; as plotter units when scaling
is off. If current scaling is not isotropic, the arc drawn is elliptical rather
than circular. Note the following about intermediate and end points:

-  If the intermediate point and end point are the same as the
    current pen location, the command draws a dot.
-  If the intermediate point is the same as either the current pen
    location or the end point, a line is drawn between the current
    pen location and the end point.
<!-- PDF page 141 -->

-    If the end point is the same as the current pen location, a circle is
drawn, with its diameter being the distance between the current
pen position and the intermediate point.
-    If the current pen position, intermediate point, and end point are
collinear, a straight line is drawn.
-    If the intermediate point does not lie between the current pen
location and the end point, and the three points are collinear, two
lines are drawn, one from the current pen location and the other
from the end point, leaving a gap between them. Refer to the
following illustration. Both lines extend to the PCL Picture Frame
limits or current window.

Figure 20-21

Table 20-31 Example: Using the RT Command (Relative Arc
        Three Point)

<Esc>E                              Reset the printer.

<Esc>%0B                            Enter HP-GL/2 mode.

IN;                              Initialize HP-GL/2 mode.
<!-- PDF page 142 -->

Table 20-31 Example: Using the RT Command (Relative Arc
              Three Point) (continued)

 SP1;                     Select pen number 1. Even though
                          there is no physical pen, the SP
                          command must be used to enable
                          printing.

 PA1000,100;              Specify the absolute point (1000,100)
                          as the starting location.

 PR;PD1500,0;             Specify relative plotting, pen down,
                          and draw (1500,0) relative plotter
                          units from the current pen location
                          (1000,100).

 PU-1850,1050; PD350,0;   Lift the pen, move (-1850,1050)
                          relative coordinates, place the pen
                          down, and draw a line 350 plu in the
                          X direction.

 PU-350,-700; PD350,0;    Lift the pen, move (-350,-700) plu from
                          the current location, place the pen
                          down, and draw a line 350 plu in the X
                          direction.

 PU0,-350;PD0,            Lift the pen, move 350 plu to the left,
 1500,1500,0;             place the pen down, draw a line 1500
                          plu up and then another line 1500
                          units to the right.

 RT700,-750,0,-1500;      Draw an arc from the current pen
                          position through a point (700,-750) plu
                          away, with an ending point (0,-1500)
                          plu from the beginning of the arc.

 PU700,850;PD;            Lift the pen and move it (700,850) plu
                          from the current pen position; pen
                          down.
<!-- PDF page 143 -->

Table 20-31 Example: Using the RT Command (Relative Arc
Three Point) (continued)

RT100,-100,0,-200;       Draw an arc from the current pen
           position, through a point (100,-100)
           plu away, with an ending point (0,-200)
           from the starting point of the arc.

PU100,100;PD200,0;       Lift the pen and move it (100,100) plu
           from the current pen position, pen
           down, and draw a line 200 plu in the
           X direction.

<Esc>%0A                    Enter the PCL mode.

<Esc>E                      Send a reset to end the job and eject
           the page.

Figure 20-22
<!-- PDF page 144 -->

Table 20-32

 Related Commands               Group

 AA, Arc Absolute               The Vector Group
 AR, Arc Relative

 AT, Absolute Arc Three Point

 BR, Bezier Relative

 BZ, Bezier Absolute
 CI, Circle

 LA, Line Attributes            The Line and Fill Attributes Group

 LT, Line Type
 PW,Pen Width
