# PR, Plot Relative

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 136-138.

<!-- PDF page 136 -->

This command establishes relative plotting and moves the pen to
specified points, with each move relative to the current pen location.

          PR X,Y[,...;]

or

          PR [;]

 Parameter                   Format          Functional Range           Default

 X,Y (increments)            current         -2^30 to 2^30 - 1            no default
                             units

 * PR and PE have extended ranges of -2^30 to 2^30 - 1 plotter units. If the current pen
   position goes out of this range,the printer ignores HP-GL/2 commands until it
   receives an absolute PA or PE coordinate within the extended range.
The printer interprets the parameters as follows:

-   No Parameters — Defaults to relative plotting mode for
     subsequent commands.
-   X, Y (Increments) — Specify incremental moves relative to the
     current pen location. When you include more than one relative
     coordinate pair, the pen moves to each point in the order given
     (relative to the previous point), using the current pen up/down
     status. If the pen is up, PR moves the pen to the point; if the pen
     is down, PR draws a line to the point. Lines are drawn using the
     current line width, type, and attributes.
     • When you use the symbol mode (SM) command, PR draws
       the specified symbol at each X,Y coordinate. When you use
       the polygon mode (PM) command, the X,Y coordinates enter
       the polygon buffer (and are used when the polygon is edged
       or filled).
     • Coordinates are interpreted in current units: as user-units
       when scaling is on; as plotter units when scaling is off.
<!-- PDF page 137 -->

Table 20-28 Example: Using the PR Command
<Esc>E               Reset the printer.
<Esc>%0B             Enter HP-GL/2 mode.
IN;                  Initialize HP-GL/2 mode.

SP1;                 Select pen number 1. The SP command must
be used to enable printing.

PA10,10;PD;          Move to absolute position (10,10) and put the
pen down.

PR2500,0,-2500,      Specify relative plotting and draw lines
1500,0,-1500;        beginning at (10,10) and then moving the
relative coordinate distances indicated.
<Esc>%0A             Enter the PCL mode.
<Esc>E               Send a reset to end the job and eject the page.

Figure 20-20

Note   If an odd number of coordinates is specified (an X coordinate without
a corresponding Y coordinate), the printer ignores the last unmatched
coordinate.
<!-- PDF page 138 -->

Table 20-29

 Related Commands                   Group

 PA, Plot Absolute                  The Vector Group
 PD, Pen Down

 PE, Polyline Encoded

 LA, Line Attributes                Line and Fill Attributes Group

 LT, Line Type

 PW, Pen Width

 SM, Symbol Mode
