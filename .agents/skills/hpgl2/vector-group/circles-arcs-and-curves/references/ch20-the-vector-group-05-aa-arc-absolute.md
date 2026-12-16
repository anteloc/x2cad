# AA, Arc Absolute

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 101-105.

<!-- PDF page 101 -->

This command draws an arc, using absolute coordinates, which starts
at the current pen location and pivots around the specified center
point.

          AA Xcenter,Ycenter,sweep angle[,chord angle;]

 Parameter        Format          Functional Range           Default
 Xcenter,Ycenter current units    -2^30 to 2^30 - 1            no default

 sweep angle      clamped real    -32768 to 32767            no default

 chord angle      clamped real    0.5° to 180°               5°

The AA command draws an arc starting at the current pen location
using the current pen up/down status and line type and attributes.
After drawing the arc, the pen location remains at the end of the arc.
<!-- PDF page 102 -->

Note         Do not use an adaptive line type when drawing arcs with small chord
angles. The printer attempts to draw the complete pattern in every
chord (there are 72 chords in a circle using the default chord angle).

-  XCenter, YCenter — Specify the absolute location of the center
    of the arc. (The center of the arc is the center of the circle that
    would be drawn if the arc was 360 degrees.)
-  Coordinates are interpreted in current units: as user-units when
    scaling is on; as plotter units when scaling is off. If current scaling
    is not isotropic, the arc drawn is elliptical rather than circular.
-  Sweep Angle — Specifies in degrees the angle through which
    the arc is drawn. A positive angle is drawn in a positive direction
    (angle of rotation); a negative angle is drawn in the negative
    direction.
-   Chord Angle — Specifies the chord angle used to draw the arc.
    The default is a chord angle of 5 degrees. The chord angle
    specifies, in degrees, the maximum angle created when lines
    from each end of the chord intersect the center point of the circle
    (see drawing below). The smaller the chord angle, the smoother
    the curve.

Figure 20-7 Chord Angle
<!-- PDF page 103 -->

-    For a specific chord angle, a circle or arc always has the same
number of chords, regardless of its size. For example, for the
default chord angle, a circle is always composed of 72 chords
(360°/5° per chord = 72 chords). This results in larger circles
appearing less smooth than smaller circles with the same chord
angle; setting the chord angle to a smaller number will help large
circles or arcs appear more smooth (see Figure 20-8).

Figure 20-8 Changing Arc Smoothness with the Chord Angle

Table 20-6     Example: Varying the Chord Angle
<Esc>E                 Reset the printer.
<Esc>%0B               Enter HP-GL/2 mode.

IN;                    Initialize HP-GL/2 mode.
SP1;                   Select pen number 1. Even though there is no
                 physical pen, the SP command must be used to
                 enable printing.

PA2000,0;              Specify (2000,0) as the starting point.

PD;AA0,0,45,25;        With the pen down, draw a 45° arc (positive
                 angle) with center coordinates of (0,0) and a
                 chord angle of 25°.
PU1050,1060;           Lift the pen and move to (1050,1060).

PD;AA0,0,-45,10;       With the pen down, draw a 45° arc (negative
                 angle) using the same center point as the first
                 arc, but with a 10° chord angle.
<!-- PDF page 104 -->

Table 20-6    Example: Varying the Chord Angle (continued)

 PU1000,0;             Lift the pen and move to (1000,0).
 PD;AA0,0,45;          With the pen down, draw another 45° arc
                       (positive angle) with the same center point,
                       but with the default chord angle (5°).
 <Esc>%0A              Enter the PCL mode.
 <Esc>E                Send a reset to end the job and eject the page.

Figure 20-9

Table 20-7

 Related Commands                 Group

 AT, Absolute Arc Three Point     The Vector Group

 BR, Bezier Relative

 BZ, Bezier Absolute

 AR, Arc Relative
 CI, Circle

 RT, Relative Arc Three Point
<!-- PDF page 105 -->

Table 20-7

LA, Line Attributes                The Line and Fill Attributes Group
LT, Line Type

PW, Pen Width
