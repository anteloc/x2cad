# FP, Fill Polygon

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 21 "The Polygon Group"; PDF pages 175-177.

<!-- PDF page 175 -->

This command fills the polygon currently in the polygon buffer. Use
FP to fill polygons defined in polygon mode or with the Edge
Rectangle or Edge Wedge commands (EA, ER, EW, RA, RR, or WG).

           FP fill method [;]

or

           FP [;]

    Parameter       Format      Functional Range         Default

    fill method     clamped     0 or 1                   0 (odd-even fill)
                    integer

-    Fill Method — Specifies the algorithm used to determine which
      portions of the polygon are “inside” the polygon and therefore are
      to be filled:
      • 0 -- Even/odd fill algorithm (default)
      • 1 -- Non-zero winding fill algorithm

Note     Even/odd (method 0) and Non-zero (method 1) winding fill methods
are described in detail under “Filling Polygons,” earlier in this chapter.

The FP command fills any polygon that is currently in the polygon
buffer. FP accesses the data in the polygon buffer, but does not
clear the buffer or change the data in any way.
<!-- PDF page 176 -->

The FP command fills between points defined with either the pen
down or the pen up. The polygon is filled using the current pen, fill
type, line type and attributes (if the fill type is not raster). The FP
command includes an automatic pen down. When the command
execution is complete, the original pen location and up/down status
are restored.

The example on the next page creates a polygon composed of two
subpolygons. In this case, the FP command fills alternating areas,
beginning with the outside area.

Table 21-17 Example

 <Esc>E                   Reset the printer.

 <Esc>%0B                 Enter HP-GL/2 mode.

 IN;                  Initialize HP-GL/2 mode.

 SP1;                 Select pen number 1. Even though there is no
                      physical pen, the SP command must be used
                      to enable printing.

 PA1500,1500;         Specify absolute plotting and move to
                      (1500,1500).

 PM0;CI1000,60;       Enter the polygon mode, store a circle with
 PA1500,1500;         radius of 1000 plu and a 60° chord angle,
 CI500;PM2;           store a pen move to (1500,1500), and another
                      circle with a 500 plu radius and a 5° (default)
                      chord angle. Close the current polygon and
                      exit polygon mode.

 LT4;FT3,50,45;       Select line type 4 and fill type 3. Specify a 50
                      plu distance between the fill lines, and slant
                      the lines at a 45° angle.

 FP;                  Using even-odd fill method, fill the polygon
                      currently in the polygon buffer with the line
                      and fill types just specified.

 <Esc>%0A                 Enter the PCL mode.

 <Esc>E                   Send a reset to end the job and eject the page.
<!-- PDF page 177 -->

     Figure 21-20

     Table 21-18

     Related Commands              Group

     EA, Edge Rectangle Absolute   The Polygon Group

     ER, Edge Rectangle Relative

     EW, Edge Wedge

     PM, Polygon Mode

     RA, Fill Rectangle Absolute

     RR, Fill Rectangle Relative

     WG, Fill Wedge

     FT, Fill Type                 The Line and Fill Attributes Group

     LA, Line Attributes

     LT, Line Type

     PW, Pen Width
