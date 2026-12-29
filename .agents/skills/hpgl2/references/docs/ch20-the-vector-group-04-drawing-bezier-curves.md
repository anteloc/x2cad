# Drawing Bezier Curves

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 100-101.

<!-- PDF page 100 -->

The Bezier Absolute (BZ) and Bezier Relative (BR) commands use
your current pen position as the first control point in the Bezier curve.
You specify the second, third, and fourth control points. If you are
drawing more than one curve, the fourth control point of the first curve
(X3, Y3) becomes the first control point of the next curve.

The following example shows a simple command sequence using
BZ to draw a Bezier Curve in the shape of a sine wave (shown in the
figure following the example).

Table 20-5    Example: Drawing Bezier Curves
<Esc>E                      Reset the printer.
<Esc>%0B                    Enter HP-GL/2 mode.
IN;                         Initialize HP-GL/2.

SP1;                        Select pen number 1. The SP command
                            must be used to enable printing.

PA1000,5000;PD;             Specify absolute plotting and move to
                            position (1000,5000); pen down.
BZ2000,8000,                Draw a Bezier curve with (1000,5000) as
4000,2000,5000,5000;        the starting point (first control point).
                            Specify (2000,8000), (4000,2000), and
                            (5000,5000) as the second, third, and
                            fourth control points.
<Esc>%0A                    Enter the PCL mode.
<!-- PDF page 101 -->

Table 20-5     Example: Drawing Bezier Curves (continued)
 <Esc>E                     Send a reset to end the job and eject the
                            page.

Figure 20-6 Bezier Curves
