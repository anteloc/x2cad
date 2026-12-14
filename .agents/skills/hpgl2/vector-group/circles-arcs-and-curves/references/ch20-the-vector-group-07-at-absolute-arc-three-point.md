# AT, Absolute Arc Three Point

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 108-111.

<!-- PDF page 108 -->

This command draws an arc segment, using absolute coordinates,
from a starting point, through an intermediate point, to an end point.
Use AT when you know these three points of an arc.

          AT Xinter,Yinter, Xend,Yend[,chord angle;]

 Parameter          Format              Functional Range        Default

 Xinter, Yinter     current units       -2^30 to 2^30 - 1         no default

 Xend, Yend         current units       -2^30 to 2^30 - 1         no default

 chord angle        clamped real        0.5° to 180°            5°

The AT command uses the current pen location and two specified
points to calculate a circle and draw the appropriate arc segment of
its circumference. The arc starts at the current pen location, using the
current pen, line type, line attributes and pen up/down status. You
specify the intermediate and end points. After drawing the arc, the
pen location remains at the end of the arc.

-  XInter,YInter — Specify the absolute location of an intermediate
    point of the arc. The arc is drawn in a positive or negative angle
    of rotation, as necessary, so that it passes through the inter-
    mediate point before the end point.
-  XEnd,YEnd — Specify the absolute location of the end point of
    the arc.
-  Chord Angle — Specifies the chord angle used to draw the
    arc. The default is a chord angle of 5°. (The Arc Absolute (AA)
    command description [earlier in this chapter] contains more
    information on chords and chord angles.)
Intermediate and end point coordinates are interpreted in current
units: as user-units when scaling is on; as plotter units when scaling
is off. If current scaling is not isotropic, the arc drawn is elliptical rather
than circular. Note the following about locating the intermediate and
end points:

-  If the intermediate point and end point are the same as the
    current pen location, the command draws a dot.
-  If the intermediate point is the same as either the current pen
    location or the end point, a line is drawn between the current
    pen location and the end point.
<!-- PDF page 109 -->

-    If the end point is the same as the current pen location, a circle
is drawn, with its diameter being the line from the current pen
position to the intermediate point.
-    If the current pen position, intermediate point, and end point are
collinear, a straight line is drawn.
-    If the intermediate point does not lie between the current pen
location and the end point, and the three points are collinear,
two lines are drawn; one from the current pen location and the
other from the end point, leaving a gap between them. Refer to
the following illustration. Both lines extend to the PCL Picture
Frame limits or current window.

Figure 20-11

Table 20-10 Example: Using the AT Command
<Esc>E                           Reset the printer.
<Esc>%0B                         Enter HP-GL/2 mode.

IN;                              Initialize HP-GL/2 mode.

SP1;                             Select pen number 1 (black).

PA1000,100;                      Specify (1000,100) as the starting
PD2500,100;                      location, place the pen down, and
                           draw a line to (2500,100).

PU650,1150;                      Lift the pen, move to (650,1150),
PD1000,1150;                     place the pen down, and draw a line
                           to (1000,1150).
<!-- PDF page 110 -->

Table 20-10 Example: Using the AT Command (continued)

 PU650,450; PD1000,450;    Lift the pen, move to (650,450), place
                           the pen down, and draw a line to
                           (1000,450).

 PU1000,100;               Lift the pen, move to (1000,100),
 PD1000,1500, 2500,1500;   place the pen down, draw a line to
                           (1000,1500), then to (2500,1500).

 AT3200,800,2500,100;      Print an arc, starting at current pen
                           position (2500,1500), passing
                           through (3200,800) and ending at
                           (2500,100).

 PU3200,900;PD;            Lift the pen, move to (3200,900) and
                           set the pen down.

 AT3300,800,3200,700;      Print an arc, starting at the current
                           pen position, passing through
                           (3300,800) and ending at (3200,700).
 PU3300,800; PD3500,800;   Lift the pen, move to (3300,800), pen
                           down, and draw a line to (3500,800).
 <Esc>%0A                  Enter the PCL mode.
 <Esc>E                    Send a reset to end the job and eject
                           the page.

Figure 20-12
<!-- PDF page 111 -->

Table 20-11

Related Commands                    Group

AA, Arc Absolute                    The Vector Group
AR, Arc Relative
