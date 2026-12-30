# DI, Absolute Direction

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 273-280.

<!-- PDF page 273 -->

This command specifies the slope or direction at which characters are
drawn, independent of P1 and P2 settings. Use DI to change labeling
direction when you are labeling curves in line charts, schematic
drawings, blueprints, and survey boundaries.

         DI run,rise [;]

or

         DI [;]

Table 23-12

 Parameter         Format          Functional Range          Default

 run (or cos θ)    clamped real    –32768 to 32767           1

 rise (or sin θ)   clamped real    –32768 to 32767           0

The DI command updates the Carriage Return point to the current
location. While DI is in effect, with or without parameters, the label
direction is not affected by changes in the locations of P1 and P2.
However, the Define Variable Text Path (DV) command interacts
with the DI command (and DR), as explained later in this section.

-   No Parameters — Defaults the label direction to absolute and
     horizontal (parallel to X-axis). Equivalent to (DI1,0).
-   Run or Cos θ — Specifies the X-component of the label
     direction.
-   Rise or Sin θ — Specify the Y-component of the label direction.
     • Together, the parameters specify the slope and direction of the
       label.
<!-- PDF page 274 -->

You can express the parameters in measured units as rise and run, or
using the trigonometric functions cosine and sine according to the
following relationship.

Where: run and rise = number of measured units

θ = the angle measured in degrees

sin θ/cos θ = rise/run

θ = tan–1(rise/run)

and

tan θ = sin θ/cos θ

Note that the run and rise determine the slope or angle of an
imaginary line under the base of each character in the label. Refer to
the following illustration.

Figure 23-15Character Slope Rise and Run

When plotting in horizontal mode (you have not used the DV
command), the run and rise appear to determine the slope of the
entire label. However, if you have used the Define Variable Text Path
(DV) command to label in a vertical path, the label appears to slant in
the opposite direction, even though the base of each letter is plotted
on the same slope. The following illustration compares how labels
plotted with the same run and rise parameters appear with horizontal
(DV0) and vertical (DV1) text paths.
<!-- PDF page 275 -->

       Figure 23-16Effect of Horizontal and Vertical Text Paths

Note   If an SB1; command has been sent, the printer draws the label along
       the nearest perpendicular. In the case of bisection, the angle is
       rounded down (e.g., 45° would round to 0°). Refer to the following
       illustration.

       Figure 23-17Scalable Versus Bitmap Variable Text Path Printing

       Suppose you want your label plotted in the direction shown in the
       following illustration. You can do this in one of two ways: measure the
       run and rise, or measure the angle.
<!-- PDF page 276 -->

Figure 23-18Label Print Direction Rise and Run

To measure the run and rise, first draw a grid with the lines parallel to
the X- and Y-axis. The grid units should be the same size on all sides,
but their actual size is irrelevant. Then, draw a line parallel to the label
and one parallel to the X-axis. The lines should intersect to form an
angle.

Select a point on the open end of your angle (where another line
would create a triangle). On the line parallel to the X-axis, count the
number of grid units from the intersection of the two lines to your
selected point. This is the run. In the illustration above, the run is 8.5.
Now, count the number of units from your selected point along a
perpendicular line that intersects the line along the label. This is
the rise. In the illustration above, the rise is 4.9.

Your DI command using the run and rise is (DI8.5,4.9).

If you know the angle (θ), you can use the trigonometric functions
sine (sin) and cosine (cos). In this example,θ = 30°, cos 30° = 0.866,
and sin 30° = 0.5.

Your DI command using the sine and cosine would be (DI.866,.5).

Whichever set of parameters you use, the label is drawn in the same
direction as shown in the previous illustration.
<!-- PDF page 277 -->

When using either method, at least one parameter must not be zero.
The ratio of one parameter to the other is more important than the
actual numbers. The following table lists three common label angles
produced by using 1’s and 0’s.

Table 23-13

DI Command                                       Label Direction

DI 1,0                                           horizontal

DI 0,1                                           vertical

DI 1,1 or DI 0.7,0.7                             45° angle
(or any parameters equal to each other)

The relative size and sign of the two parameters determine the
amount of rotation. If you imagine the current pen location to be the
origin of a coordinate system for the label, you can see that the signs
of the parameters determine which quadrant the label is in.

Table 23-14 Example: Using the DI Command
<Esc>E               Reset the printer.
<Esc>%0B             Enter HP-GL/2 mode.

IN;                  Initialize HP-GL/2 mode.

SP1;                 Select pen number 1. Even though there is no
physical pen, the SP command must be used
to enable printing.

PA3500,2500;         Enter absolute plotting mode and move to
(3500,2500).

DT*;                 Define (*) as the label terminator.
DI1,1;LB             Print the word “DIRECTION” in the first
DIRECTIONCR*;        quadrant and send a Carriage Return to return
the pen to the Carriage Return point
(3500,2500).

DI1,-1;LB            Print the same word in the fourth quadrant and
DIRECTIONCR*;        return the carriage to the Carriage Return
point.
<!-- PDF page 278 -->

Table 23-14 Example: Using the DI Command (continued)

DI-1,-1;LB           Print the same word in the third quadrant and
DIRECTIONCR*;        Carriage Return.
DI-1,1;LB            Print the word in the fourth quadrant and
DIRECTIONCR*;        Carriage Return.
<Esc>%0A             Enter the PCL mode.
<Esc>E               Send a reset to end the job and eject the page.

Figure 23-19Varying Print Direction with DI Command Parameter
              Sign

The DI command remains in effect until another DI or DR command is
executed, or the printer is initialized or set to default conditions.

The following example illustrates the use of positive and negative
parameters, the use of the cosine and sine, how the LB command
updates the current pen location, and how DI updates the Carriage
Return point.
<!-- PDF page 279 -->

Table 23-15 Example: Another DI Example
<Esc>E               Reset the printer.
<Esc>%0B             Enter HP-GL/2 mode.
IN;                  Initialize HP-GL/2 mode.

SP1;                 Select pen number 1. Even though there is
no physical pen, the SP command must be
used to enable printing.

PA3500,2500;         Specify absolute plotting and move to
(3500,2500).

DT#,1;               Define the “#” character as the label
terminator.
DI0,1;LB__1990#;     Set the label direction to print at 90° and
print “__1990”.

DI1,1;LB__1991#;     Set the label direction to 45° and print
“__1991”.

DI1,0;LB__1992#;     Set the label direction to 0° and print
“__1992”;
DI,.71,-.71;         Change the label direction using the cosine
LB1993#;             and sine of 315° and print “__1993”.

DI,0,-1;LB__1994     Change the label direction using the cosine
CR#;                 and sine of 270° and print “__1994”;
Carriage Return.

DI,-.71,-.71;        Set the label direction using the cosine and
LB__1995             sine of 270° and print “__1995”; Carriage
CR#;                 Return.

DI,-1,0;LB__1996     Set the label direction using the cosine and
CR#;                 sine of -180° and print “__1996”; Carriage
Return.
<Esc>%0A             Enter the PCL mode.
<Esc>E               Send a reset to end the job and eject the
page.
<!-- PDF page 280 -->

Figure 23-20

Table 23-16

Related Commands                Group

CF, Character Fill Mode         The Character Group
CP, Character Plot

DR, Relative Direction

DV, Define Variable Text Path
LB, Label

SB, Scalable or Bitmap Fonts

SI, Absolute Character Size

SL, Character Slant

SR, Relative Character Size

Table 23-17 POSSIBLE ERROR CONDITIONS

Error Condition                 Printer Response

both parameters = 0             ignores command
or
number out of range
