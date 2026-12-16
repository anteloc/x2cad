# CI, Circle

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 117-121.

<!-- PDF page 117 -->

This command draws the circumference of a circle using the specified
radius and chord angle. If you want a filled circle, refer to the WG or
PM commands.

         CI radius[,chord angle;]

Parameter       Format          Functional Range            Default

radius          current units   -2^30 to 2^30 - 1             no default

chord angle     clamped real    0.5° to 180°                5°

The CI command includes an automatic pen down. When a CI
command is received, the pen lifts, moves from the center of the
circle (the current pen location) to the starting point on the
circumference, lowers the pen, draws the circle, then returns
with the pen up to the center of the circle. After the circle is drawn,
the previous pen up/down status is restored. To avoid leaving a dot
at the center of the circle, move to and from the circle’s center with
the pen up.

-  Radius — Measured from the current pen location. Coordinates
    are interpreted in current units: as user-units when scaling is on;
    as plotter units when scaling is off.
-  Chord Angle — Specifies the chord angle used to draw the arc.
    The default is a chord angle of 5°. Refer to the Arc Absolute (AA)
    command discussion, earlier in this chapter, for an explanation of
    the chord angle.
Each chord of the circle is drawn using the currently defined line
type, width, and attributes. (Refer to Chapter 22, The Line and Fill
Attributes Group, for more information.) Do not use an adaptive
(negative) line type to draw a circle, as the printer attempts to draw
a complete pattern for every chord (72 with the default chord angle).
Always use isotropic scaling in drawings that contain circles, unless
you want your circles to "stretch" with aspect ratio changes of the
drawing (anisotropic scaling may produce an ellipse). For more
information, refer to Chapter 19 for a scaling discussion and for the
Scale (SC) command description.
<!-- PDF page 118 -->

Figure 20-15

Table 20-16 Example: Effects of Chord Angle on Circle
              Smoothness
 <Esc>E                        Reset the printer.
 <Esc>%0B                      Enter HP-GL/2 mode.

 IN;                           Initialize HP-GL/2 mode.

 SP1;                          Select pen number 1 (black).

 SC-3000,3000, -2000,2000,1;   Specify scaling mode, making P1
                               equal to (-3000,-2000) user-units
                               and P2 equal to (3000,2000)
                               user-units. Isotropic scaling is
                               specified.

 PA-1700,2000; CI750,45;       Specify absolute plotting and
                               move to (-1700,2000), the center
                               of the circle to be drawn. Draw
                               a circle with a radius of 750
                               user-units and a chord angle
                               of 45°.

 PA300,2000; CI750,30;         Specify absolute plotting and
                               move to (300,2000) to draw
                               another circle. Draw this circle
                               with a radius of 750 user-units
                               and a chord angle of 30°.
<!-- PDF page 119 -->

Table 20-16 Example: Effects of Chord Angle on Circle
Smoothness (continued)

PA-1700,-200; CI750,15;       Specify absolute plotting and
                move to (-1700,-200), the center
                point of a third circle. Draw this
                circle with a radius of 750
                user-units and a chord angle
                of 15°.

PA300,-200;CI750;             Specify absolute plotting and
                move to (300,-200), the center of
                the fourth circle. Draw this circle
                with a radius of 750 user-units
                and a chord angle of 5° (default).
<Esc>%0A                      Enter the PCL mode.
<Esc>E                        Send a reset to end the job and
                eject the page.

Figure 20-16
<!-- PDF page 120 -->

Table 20-17 Example: Drawing Circles with Different Radii and
              Line Types
 <Esc>E                 Reset the printer.
 <Esc>%0B               Enter HP-GL/2 mode.
 IN;                    Initialize HP-GL/2 mode.

 SP1;                   Select pen number 1 (black).

 SC-75,75,-75,75,1;     Set up user scaling with (-75,-75) as P1 and
                        (75,75) as P2; the "1" parameter specifies
                        isotropic scaling.

 PA0,0;                 Specify absolute plotting and move to
                        user-unit location (0,0).
 LT;CI5;                Specify a default line type (solid) and draw a
                        circle with a radius of 5 user-units.

 LT0;CI-12;             Select line type 0 (dotted) and draw a circle
                        with a radius of 12 user-units (the minus
                        sign indicates starting at the 180° point).

 LT1;CI19;LT2; CI-26;   Select line type 1 and draw a circle with a
                        radius of 19 user-units. Then select line
                        type 2 and draw a circle with a radius of
                        26 user-units.
 LT3;CI33;LT4; CI-40;   Select line type 3, draw a circle with a
                        radius of 33 user-units. Then select line
                        type 4 and draw a circle with radius of
                        40 user-units.

 LT5;CI47;LT6;CI54;     Draw the outer two circles; the first with a
                        line type of 5 and a radius of 47 user-units;
                        the second with a line type of 6 and a radius
                        of 54 user-units.
 <Esc>%0A               Enter the PCL mode.
 <Esc>E                 Send a reset to end the job and eject the
                        page.
<!-- PDF page 121 -->

     Figure 20-17

     Table 20-18

     Related Commands               Group

     EW, Edge Wedge                 The Polygon Group

     WG, Fill Wedge

     SC, Scale                      The Configuration/Status Group

     AA, Arc Absolute               The Vector Group

     AR, Arc Relative

     AT, Absolute Arc Three Point

     RT, Relative Arc Three Point

     LA, Line Attributes            The Line and Fill Attributes Group
     LT, Line Type

     PW, Pen Width
