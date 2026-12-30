# WG, Fill Wedge

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 189-195.

<!-- PDF page 189 -->

This command defines and fills any wedge. Use WG to draw filled
sections of a pie chart.

          WG radius,start angle,sweep angle[,chord angle;]

 Parameter          Format            Functional Range       Default

 radius             current unit      -2^30 to 2^30 - 1        —

 start angle        clamped real      -32768 to 32767        —
 sweep angle        clamped real      ±360°                  —

 chord angle        clamped real      0.5° to 180°           5°
<!-- PDF page 190 -->

The WG command defines and fills a wedge using the current pen,
fill type, and line types. The WG command includes an automatic pen
down. When the command operation is complete, the original pen
location and up/down status are restored.

The only difference between the WG command and the EW (Edge
Wedge) command is that the WG command produces a filled wedge,
and the EW, an outlined one.

Always use isotropic scaling in any drawing that contains wedges (to
avoid drawing an elliptical wedge). (Refer to the discussion of scaling
in Chapter 17 for more information.)

Figure 21-26Fill Wedge with Scaling

-  Radius — Specifies the distance from the current pen location
    to the start of the wedge’s arc. Since the wedge is a portion of a
    circle, this parameter is the radius of the circle. It specifies the
    distance from the current pen location (which becomes the center
    of the circle), to any point on the circumference of the circle.
    • The radius is interpreted in current units: as user-units when
      scaling is on; as plotter units when scaling is off. The sign of
      the radius (+ or -) determines the location of the zero-degree
      reference point. The illustration following the parameter
      descriptions shows the location of the zero-degree reference
      point for a positive and negative radius.
-  Start Angle — Specifies the beginning point of the arc as the
    number of degrees from the zero-degree reference point. A
    positive start angle positions the radius in the positive direction
    (the direction from the +X-axis toward the +Y-axis) from the
    zero-degree reference point; a negative start angle positions
    the radius in a negative direction from the zero-degree reference
    point. If you specify a start angle greater than 360°, a start angle
    equal to the remainder of the start angle/360° is used.
<!-- PDF page 191 -->

-  Sweep Angle — Specifies in degrees the angle through which
the arc is drawn. A positive angle draws the angle in the positive
direction (angle of rotation - +X-axis to the +Y-axis); a negative
angle draws the angle in the negative direction (+X-axis to the –
Y-axis). (Note, the relation of the +X-axis to the +Y-axis/–Y-axis
can change as a result of scaling point or scaling factor changes.)
If a sweep angle greater than 360 degrees is specified, a
360-degree angle is used.
-  Chord Angle — Specifies the chord angle used to define the arc.
The default is 5 degrees. Refer to the “Chord Angle” discussion in
the Arc Absolute (AA) command discussion (Chapter 20) for
information on setting the chord angle.

Figure 21-27
<!-- PDF page 192 -->

Table 21-26 Example: Filling then Edging vs.
              Edging then Filling Chart

 <Esc>E                  Reset the printer.

 <Esc>%0B                Enter HP-GL/2 mode.
 IN;                 Initialize HP-GL/2 mode.

 SP1;                Select pen number 1. Even though there is
                     no physical pen, the SP command must be
                     used to enable printing.

 SC-3000,3000,       Set up user scaling, with P1 being
 -2000,2000,1;       (-3000,-2000) and P2 being (3000,2000).
                     Specify isotropic scaling.

 PA0,0;FT3,75,45;    Enter absolute plotting mode and move to
 WG-1000,90,180;     user-unit position (0,0). Select fill type 3
                     (parallel lines), with 75 user-units between
                     lines and the lines slanted 45°. Fill a wedge
                     with the current fill pattern; use a radius of
                     1000 user-units, a starting angle of 90° and
                     a sweep angle of 180°. The zero-degree
                     reference point is on the left side of the
                     circle (indicated by the negative radius
                     parameter [-1000]).
 EW-1000,90,180;     Draw an outline (edge) around the same
                     wedge.

 FT4,60,45;          Select fill type 4 (cross-hatching), specifying
 WG-1000,330,120;    60 user-units between lines and with the
                     lines tilted at 45°. Fill a wedge that has the
                     same radius and center point, but with a
                     starting angle of 330° and a sweep angle
                     of 120°.

 EW-1000,330,120;    Edge the same wedge.

 PR-60,110;FT1;      Specify relative plotting and move the pen
                     60 user-units to the left and 110 units up.
                     Select fill type 1 (solid black).

 WG-1000,270,60;     Fill a wedge with a radius of 1000
                     user-units, a start angle of 270°, and a
                     sweep angle of 60°.

 EW-1000,270,60;     Edge the outline of the wedge that was
                     just filled.
<!-- PDF page 193 -->

Table 21-26 Example: Filling then Edging vs.
Edging then Filling Chart (continued)

<Esc>%0A                     Enter the PCL mode.

<Esc>E                       Send a reset to end the job and eject the
           page.

Figure 21-28

The center point of the above circle is located at (0,0).

Note   When transparency mode (TR command) is opaque, filling then
edging an object may produce different results from edging and then
filling. This is especially true when large pen widths are used. The
following example illustrates this.

Table 21-27 Example:

<Esc>E                    Reset the printer.

<Esc>%0B                  Enter HP-GL/2 mode.
IN;                   Initialize HP-GL/2 mode.

SP1;                  Select printer logical pen number 1.

TR0;                  Set transparency mode OFF (opaque)
PU4000,6000;          Position pen.
<!-- PDF page 194 -->

Table 21-27 Example: (continued)

 PW5;                 Select pen width of 5 units.
 PM0;                 Enter polygon mode.

 CI1000;              Draw a circle with a radius of 1000 units.

 PM2;                 Close polygon and exit polygon mode.

 FT10,30;             Select 30% shading fill type.

 FP;EP;               Fill then Edge polygon.

 PU4000,3000;         Select pen position (4000, 3000) for second
                      circle.

 PM0;                 Enter polygon mode.

 CI1000;              Draw another circle with a radius of 1000 units.

 PM2;                 Close polygon and exit polygon mode.

 EP;FP;               Edge then fill polygon (circle).

 <Esc>%0A                 Enter the PCL mode.

 <Esc>E                   Send a reset to end the job and eject the page.

Figure 21-29

The center of the left circle is located at (4000,3000). The center of
the right circle is located at (4000,6000).
<!-- PDF page 195 -->

     Table 21-28

     Related Commands   Group

     EP, Edge Polygon   The Polygon Group
     EW,Edge Wedge

     SC, Scale          The Configuration/Status Group

     CI, Circle         The Vector Group

     FP, Fill Polygon   The Polygon Group

     FT, Fill Type      The Line and Fill Attributes Group
