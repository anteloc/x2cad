# Drawing Wedges

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 150-154.

<!-- PDF page 150 -->

A wedge is a section of a circle. Wedges are commonly used to draw
pie charts. You can draw a wedge by outlining (edging) the defined
area using the Edge Wedge (EW) command, or you can create filled
wedges using the Fill Wedge (WG) command.

The wedge commands use your current pen location as the center
point; you specify the radius, the start angle, and the sweep angle.
The radius determines the length of the two sides of the wedge.
The sign (positive or negative) of the radius determines the location
of a ‘zero-degree’ reference point. The start angle is the number of
degrees from the zero reference point at which you want to draw the
first radius. The sweep angle is the number of degrees through which
you want to draw the arc. To draw or fill a circle, simply specify a
360-degree sweep angle. Figure 21-4 shows the different parameters
of a wedge with a positive radius.

Note         A positive angle of rotation is in the direction of the +X-axis to the
+Y-axis as shown below. A negative angle of rotation is in the
direction of the +X-axis to the –Y-axis.

Figure 21-3

Note         The relationship of the +X-axis to +Y-axis (and –Y-axis) can change
as a result of the scaling point or scaling factor changes, thus,
changing the direction of a positive (or negative) angle of rotation.
<!-- PDF page 151 -->

Figure 21-4 Drawing Wedges

The following example draws a wedge using the EW command. The
radius of the wedge is 600 plotter units, the wedge begins 90° from
the zero-degree reference point, and the wedge “sweeps” for 60°.

Note   In the example plots, some reference points are added which are not
part of the example plot. These reference points are added for
clarification.

Table 21-5   Example: Drawing Wedges

<Esc>E                Reset the printer.
<Esc>%0B              Enter HP-GL/2 mode.

IN;               Initialize HP-GL/2 mode.

SP1;              Select pen number 1. Even though there is no
                  physical pen, the SP command must be used to
                  enable printing.
PA2500,3500;      Specify absolute plotting and move to location
                  (2500,3500).
<!-- PDF page 152 -->

Table 21-5    Example: Drawing Wedges (continued)

 EW600,90,60;       Draw the outline of a wedge, using the current
                    pen location (2500,3500) as the point of the
                    wedge. The wedge has a radius of 600 plotter
                    units, begins at 90° from the default
                    zero-degree reference point, and “sweeps” for
                    60°.
 <Esc>%0A               Enter the PCL mode.

 <Esc>E                 Send a reset to end the job and eject the page.

Figure 21-5

The following example uses different fill types with wedges and
circles.

Table 21-6    Example: Filling Wedges and Circles

 <Esc>E                           Reset the printer.

 <Esc>%0B                         Enter HP-GL/2 mode.
 IN;                          Initialize HP-GL/2 mode.

 SP1;                         Select pen number 1 (black).

 PA1400,2500;                 Select absolute plotting mode and
                              move to (1400,2500).

 WG600,150,120;               Fill a wedge with radius 600 plu, a
                              start angle of 150°, and a sweep
                              angle of 120°. Since no fill type was
                              specified, the wedge is black (solid
                              black is the default fill type).
<!-- PDF page 153 -->

Table 21-6   Example: Filling Wedges and Circles (continued)

PA2300,2500;FT3, 75,45;    Specify absolute plotting and move to
(2300,2500). Select fill type number 3
(hatching--parallel lines), with 75 plu
between hatching lines, and hatching
lines tilted at 45°.
WG600,90,180;              Fill a wedge with the current fill type;
use a radius of 600 plu, a start angle
of 90°, and a sweep angle of 180°.

FT1,0,0;WG600, 270,60;     Specify a fill type of solid black and fill
a wedge using the same center and
radius as the previous wedge. Start
the wedge at 270° with a sweep of
60°.

FT4,60,45;WG600,           Specify fill type number 4
330,120;                   (cross-hatching) with 60 plu between
lines and the lines tilted at 45°. Fill a
wedge using the same center and
radius as the previous two wedges.
Start the wedge at 330° with a sweep
of 120°.

PA3500,2500;               Select absolute plotting and move
WG400,0,360;               to (3500,2500). Create a filled circle
using the current fill type (cross-
hatching), specifying a start angle
of 0° and a 360° sweep.

PA4500,2500;FT;            Move to (4500,2500), select a solid
WG400,0,360;               fill, and fill a 360° wedge (circle).

<Esc>%0A                       Enter the PCL mode.

<Esc>E                         Send a reset to end the job and eject
the page.
<!-- PDF page 154 -->

Figure 21-6
