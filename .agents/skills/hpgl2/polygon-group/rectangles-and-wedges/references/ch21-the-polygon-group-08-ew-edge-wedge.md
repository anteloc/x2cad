# EW, Edge Wedge

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 171-175.

<!-- PDF page 171 -->

This command outlines any wedge. Use EW to draw sections of pie
charts.

         EW radius,start angle,sweep angle,[,chord angle;]

Parameter         Format           Functional Range       Default

radius            current units    -2^30 to 2^30 - 1        no default

start angle       clamped real     -32768 to 32767        no default

                                   modulo 360

sweep angle       clamped real     ±360°                  no default

chord angle       clamped real     0.5° to 180°           5°

The EW command defines and edges a wedge using the current pen,
line type and attributes. The EW command includes an automatic pen
down. When the command execution is complete, the original pen
location and up/down status are restored.

The only difference between the EW command and the WG (Fill
Wedge) command is that the EW command produces an outlined
wedge, and the WG command, a filled one.

Always use isotropic scaling in drawings that contain wedges unless
you wish the wedges to “stretch” with changes in the aspect ratio of
the drawing (causing elliptical wedges). For more information, refer to
the discussion of scaling and the Scale (SC) command description in
Chapter 19.
<!-- PDF page 172 -->

Figure 21-17Anisotropic and Isotropic Scaling

-  Radius — Specifies the distance from the current pen location
    to the start of the wedge’s arc. Since the wedge is a portion of
    a circle, this parameter is the radius of the circle. It specifies the
    distance from the current pen location (which becomes the center
    of the circle), to any point on the circumference of the circle.
    The radius is interpreted in current units: as user-units when
    scaling is on; as plotter units when scaling is off. The sign
    (positive or negative) of the radius determines the location of
    the zero-degree reference point. The illustration following the
    parameter descriptions shows the location of the zero-degree
    reference point for a positive and a negative radius.
-  Sweep Angle — Specifies the number of degrees through which
    the arc is drawn. A positive sweep angle is in the direction of the
    +X-axis to the +Y-axis; a negative sweep angle is in the direction
    of the +X-axis to the –Y-axis. However, the relative position of the
    +X-axis to the +Y-axis can change as a result of scaling point or
    scaling factor changes, thus, changing the direction of the sweep
    angle. Also, if you specify a start angle greater than 360°, a start
    angle equal to the remainder of the start angle/360° is used.
-  Chord Angle — Specifies the chord angle used to draw the arc.
    The default is a chord angle of 5 degrees. Refer to the Arc
    Absolute (AA) command discussion in Chapter 20 for further
    information on chords and chord angles.
<!-- PDF page 173 -->

Figure 21-18

Table 21-14 Example: Using EW to Draw a Pie Chart

<Esc>E                  Reset the printer.

<Esc>%0B                Enter HP-GL/2 mode.

IN;                 Initialize HP-GL/2 mode.

SP1;                Select pen number 1. Even though there is
no physical pen, the SP command must be
used to enable printing.

SC-3000,3000,       Enter the scaling mode, specifying P1 as
-2000,2000,1;       (-3000,-2000) and P2 as (3000,2000). Use
isotropic scaling.

PA0,0;              Specify absolute plotting and move to
user-unit location (0,0).
EW-1000,90,180;     Draw a wedge section with a radius of 1000
user-units, a start angle of 90°, and a sweep
angle of 180°. The minus sign before the
radius (-1000) sets the zero-degree
reference point to the left side of the drawing.
<!-- PDF page 174 -->

Table 21-14 Example: Using EW to Draw a Pie Chart

 EW-1000, 330,120;     Using the same center point and zero-degree
                       reference point, draw a wedge section outline
                       starting at 330° and sweeping 120°.
 PR-60,110;            Move the cursor 60 user-units to the left and
                       110 user-units up.

 EW-1000,270,60;       From the new center point location, draw a
                       wedge using a negative zero-reference point,
                       starting at 270° and sweeping for 60°.

 <Esc>%0A                  Enter the PCL mode.

 <Esc>E                    Send a reset to end the job and eject the
                       page.

Figure 21-19

Table 21-15

 Related Commands          Group

 EP, Edge Polygon          The Polygon Group

 FP, Fill Polygon

 WG, Fill Wedge

 SC, Scale                 The Configuration/Status Group

 CI, Circle                The Vector Group

 LA, Line Attributes       The Line and Fill Attributes Group
<!-- PDF page 175 -->

Table 21-15 (continued)

 LT, Line Type
 PW, Pen Width

Table 21-16 Possible Error Conditions

 Condition                               Printer Response

 polygon buffer overflow                 edges contents of buffer
