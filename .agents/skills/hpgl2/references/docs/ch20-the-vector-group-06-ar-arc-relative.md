# AR, Arc Relative

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 105-107.

<!-- PDF page 105 -->

This command draws an arc, using relative coordinates, which starts
at the current pen location and pivots around the specified center
point.

        AR Xincrement,Yincrement,sweep angle[,chord angle;]

Parameter              Format        Functional Range          Default

Xincrement,Yincrement current        -2^30 to 2^30 - 1           no default
                      units

sweep angle            clamped       -32768 to 32767           no default
                       real
chord angle            clamped       0.5° to 180°              5°
                       real

The AR command draws the arc starting at the current pen location
using the current pen up/down status, line type, and attributes. After
drawing the arc, the pen location remains at the end of the arc.

Note     Do not use an adaptive line type when drawing arcs with small chord
angles. The printer attempts to draw the complete pattern in every
chord (there are 72 chords in a circle using the default chord angle).

-  XIncrement, YIncrement — Specify the center of the arc relative to
    the current location. (The center of the arc is the center of the
    circle that would be drawn if the arc was 360 degrees.)
    Coordinates are interpreted in current units: as user-units when
    scaling is on; as plotter units when scaling is off. If current scaling
    is not isotropic, the arc drawn is elliptical rather than circular.
<!-- PDF page 106 -->

-     Sweep Angle — Specifies (in degrees) the angle through which
       the arc is drawn. A positive angle draws an angle in the positive
       direction (angle of rotation); a negative angle draws the angle in
       the negative direction.
-     Chord Angle — Specifies the chord angle used to draw the arc.
       The default is a chord angle of 5 degrees. Refer to the Arc
       Absolute (AA) command discussion (earlier this chapter) for
       information on setting and determining the chord angle.

Table 20-8      Example: Using Arc Relative to Draw Arcs
 <Esc>E                 Reset the printer.
 <Esc>%0B               Enter HP-GL/2 mode.

 IN;                    Initialize HP-GL/2 mode.

 SP1;                   Select pen number 1. Even though there is no
                        physical pen, the SP command must be used
                        to enable printing.

 PA1500,1500;PD;        Specify the starting position as (1500,1500)
                        and put the pen down.

 AR0,2000,80,25;        Draw an arc with a center point 0 plu in the X
                        direction and 2000 plu in the Y direction from
                        (1500,1500). Specify the arc section to be 80°
                        (positive angle), with a chord angle of 25°

 AR2000,0,80;           Draw an arc with a center point 2000 plu in the
                        X direction and 0 plu in the Y direction from the
                        current pen position. Specify the arc section to
                        be 80° (positive angle), with a default chord
                        angle (5°).
 <Esc>%0A               Enter the PCL mode.
 <Esc>E                 Send a reset to end the job and eject the page.
<!-- PDF page 107 -->

     Figure 20-10

     Table 20-9

     Related Commands               Group

     AA, Arc Absolute               The Vector Group

     AT, Absolute Arc Three Point

     BR, Bezier Relative

     BZ, Bezier Absolute

     CI, Circle

     RT, Relative Arc Three Point

     LA, Line Attributes            The Line and Fill Attributes Group
     LT, Line Type

     PW, Pen Width
