# RF, Raster Fill Definition

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 228-230.

<!-- PDF page 228 -->

This command defines a rectangular pattern that may be used as
area fill and for screened vectors (see the SV command). Use RF
to create your own fill types and screen patterns.

             RF index,width,height,pen number[,...pen number;]

or

             RF index[;]

or

             RF [;]

                                       Functional
    Parameter         Format           Range                 Default

    index             clamped          1 to 8                1 (solid)
                      integer

    width             clamped          1 to 255              –
                      integer

    height            clamped          1 to 255              –
                      integer

    pen               integer          0 or 1                –
    number

The RF command does not select a fill type; use the Fill Type (FT)
command with a type parameter of 11 and the corresponding raster
fill index number for the second parameter (for example, [FT11,3] for
an index number of 3).

-    No Parameters- Defaults all raster fill patterns to solid fill.
-    Index- Specifies the index number of the pattern being defined.
      Eight patterns can exist concurrently.
      • When you send RF with an index parameter only (RFn), the
        corresponding pattern is defaulted to solid fill.
-    Width, Height- Specify the width and height (in pixels) of the
      pattern being defined.
<!-- PDF page 229 -->

Note   A pixel is equal to the size of one dot at the current printer resolution.

-    Pen Number - Represents a pixel in the pattern being defined
and indicates its color (black or white).

              0-     White

             >0 -    Black

The pen number parameter defines pixels left to right, top to bottom.
The total number of pen number parameters should be equal to the
width times height parameters. For example, to define a pattern that
is 8 x 16 pixels, you need 128 pen number parameters. If you do not
include enough pen number parameters, the rest of the pixels are
assumed to be white (zero). Patterns are printed in rows parallel to
the plotter-unit X-axis.

Table 22-16 Example: Creating and Printing a Fill Pattern

<Esc>E                    Reset the printer.

<Esc>%0B                  Enter HP-GL/2 mode.

IN;                   Initialize HP-GL/2 mode.

SP1;                  Select pen number 1. Even though there is no
                physical pen, the SP command must be used
                to enable printing.

PU5,5;                Lift the pen and move to absolute position
                (5,5).

PA3500,2500;          Specify absolute plotting and move to
                (3500,2500).

RF2,8,4,              Define a raster fill pattern (index number 2) that
0,0,0,0,0,0,0,0,      is 8 dots wide by 4 dots high.
0,0,0,1,1,0,0,0,
0,0,0,1,1,0,0,0,
0,0,0,0,0,0,0,0;

FT11,2;               Select the user-defined pattern having an index
                number of 2.
<!-- PDF page 230 -->

Table 22-16 Example: Creating and Printing a Fill Pattern

 RR4000,800;EP;      Fill a rectangle with the fill pattern just
                     specified, with a lower left corner of
                     (3500,2500) and an upper right corner
                     4000 plu to the right and 800 plu up; edge
                     the outline of the rectangle.

 <Esc>%0A                Enter the PCL mode.

 <Esc>E                  Send a reset to end the job and eject the page.

Figure 22-20

Table 22-17

 Related
 Commands              Group

 AC, Anchor Corner     The Line and Fill Attributes Group

 FT, Fill Type

 SV, Screened
 Vectors
