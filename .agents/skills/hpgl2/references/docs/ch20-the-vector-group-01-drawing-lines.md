# Drawing Lines

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 94-96.

<!-- PDF page 94 -->

You can draw lines between two points (X,Y coordinate pairs) using
the PD (Pen Down) command and a series of absolute and/or relative
coordinate pairs. The printer draws only the portion of the line that
falls within the effective window.

Note          When using HP-GL/2 to draw lines, you can increase your printer’s
throughput by using the Polyline Encoded (PE) command to send
coordinates. The PE command requires that you convert coordinates
from decimal to base 64 or 32. This conversion especially increases
throughput when using a serial interface. The PE command, with its
parameters, is used in place of the PA, PD, PR, and PU commands.
<!-- PDF page 95 -->

In the following example, note that the PA (Plot Absolute) command
specifies absolute plotting, and the coordinate pair (0,0) sets the
beginning pen location.

Table 20-2   Example: Drawing Lines
<Esc>E                  Reset the printer.
<Esc>%0B                Enter HP-GL/2 mode.

IN;                     Initialize HP-GL/2 mode.

SP1;                    Select pen number 1 (black). You must
   use the SP command to be able to print
   HP-GL/2 images.

PA0,0;                  Begin absolute plotting from coordinate (0,0).

PD2500,0,0,1500,0,0; Specify Pen Down and draw lines between
the points.
<Esc>%0A                Enter the PCL mode.
<Esc>E                  Send a reset to end the job and eject the
   page.

Figure 20-1 Drawing lines
<!-- PDF page 96 -->

Note          Any line drawn along the border of the effective window causes the
line to be clipped, producing a line width of one-half of what it should
be. For example, in the above plot, the lines from (0,0) to (0,1500),
and (0,0) to (2500,0) is clipped.
