# Drawing Circles

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 96-97.

<!-- PDF page 96 -->

The Circle (CI) command uses your current pen position as the center
of the circle; you specify the radius of the circle.

The following example shows a simple command sequence using CI
to draw a circle with a radius of 500 plotter units.

Table 20-3    Example: Drawing Circles
<Esc>E               Reset the printer.
<Esc>%0B             Enter HP-GL/2 mode.

IN;                  Initialize HP-GL/2.
SP1;                 Select pen number 1. The SP command must
                     be used to enable printing.

PA2400,2500;         Specify absolute plotting and move to position
                     (2400,2500).

CI500;               Draw a circle with a radius of 500 plu (plotter
                     units); the center of the circle is the current pen
                     location (2400,2500).
<Esc>%0A             Enter the PCL mode.
<Esc>E               Send a reset to end the job and eject the page.
<!-- PDF page 97 -->

Figure 20-2 Drawing circles
