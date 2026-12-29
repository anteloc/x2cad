# Drawing Arcs

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 97-100.

<!-- PDF page 97 -->

The Arc Absolute (AA) and Arc Relative (AR) commands use the
following method for drawing arcs. Your current pen location becomes
one end of the arc; you specify the center point with one parameter
(setting the radius), and set another parameter to specify the number
of degrees through which you want the arc drawn.

The following illustration shows a simple command sequence using
the AA command to draw a circle and an arc:

Table 20-4   Example: Drawing Arcs
<Esc>E                Reset the printer.
<Esc>%0B              Enter HP-GL/2 mode.
IN;                   Initialize HP-GL/2.

SP1;                  Select pen number 1. Even though there is no
                      physical pen, the SP command must be used
                      to enable printing.

PA4200,2900;PD;       Set starting point to (4200,2900) and set pen
                      down.
<!-- PDF page 98 -->

Table 20-4   Example: Drawing Arcs

AA4600,2500,-180; Using the Arc Absolute command, specify the
                  pivot point of the arc, thereby setting the radius;
                  draw the arc for 180° in a negative angle of
                  rotation.
<Esc>%0A             Enter the PCL mode.
<Esc>E               Send a reset to end the job and eject the page.

Figure 20-3 Drawing arcs (1 of 3)
<!-- PDF page 99 -->

### Angle of Rotation

NoteS   A positive angle of rotation is in the direction of the +X-axis to the
+Y-axis as shown below.

A negative angle of rotation is in the direction of the +X-axis to the
&minus;Y-axis.

Figure 20-4 Drawing arcs (2 of 3)

Note    The relationship of the +X-axis to +Y-axis (and -Y-axis) can change as
a result of the scaling point or scaling factor changes, thus, changing
the direction of a positive (or negative) angle of rotation.

You can also draw arcs using the Absolute Arc Three Point (AT) and
Relative Arc Three Point (RT) commands. These commands use
three known points (your current pen location plus two points you
specify) to calculate a circle and draw the appropriate arc segment
of its circumference. The arc is drawn with a positive angle of rotation,
so that it passes through the intermediate point before the end point.
Refer to the following illustration.
<!-- PDF page 100 -->

Figure 20-5 Drawing arcs (3 of 3)
