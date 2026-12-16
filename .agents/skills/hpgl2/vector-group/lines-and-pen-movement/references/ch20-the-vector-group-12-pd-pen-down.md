# PD, Pen Down

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 123-125.

<!-- PDF page 123 -->

PU, Pen Up

LA, Line Attributes                   Line and Fill Attributes Group
LT, Line Type

PW, Pen Width

SM, Symbol Mode

PD, Pen Down
This command lowers the printer’s "logical pen" and draws
subsequent graphics commands.

         PD X,Y[,...;]

or

         PD [;]

Parameter                Format    Functional Range         Default
X,Y coordinates/         current   -2^30 to 2^30 - 1          no default
increments               units

This command emulates a pen plotter which must lower the pen to
draw lines on the page.

-   No Parameters — Prepares the printer to draw subsequent
     graphics commands.
-   X,Y Coordinates/Increments — Draws (in current units) to the
     point specified. You can specify as many X,Y coordinate pairs as
     you want. When you include more than one coordinate pair, the
     printer draws to each point in the order given.
<!-- PDF page 124 -->

       • Coordinates are interpreted in current units: as user-units
         when scaling is on; as plotter units when scaling is off.
       • Whether the PD command uses coordinates or increments
         depends on the most recently executed PA or PR command.
         If no PA or PR command is issued, absolute plotting (PA)
         is used.
       • When you use the symbol mode (SM) command, PD draws
         the specified symbol at each X,Y coordinate. When you use
         the polygon mode (PM) command, the X,Y coordinates enter
         the polygon buffer (and are used when the polygon is edged
         or filled).

Table 20-20 Example: Using the Pen Down Command
 <Esc>E                           Reset the printer.
 <Esc>%0B                         Enter HP-GL/2 mode.

 IN;                              Initialize HP-GL/2 mode.

 SP1;                             Select pen number 1. Even though
                                  there is no physical pen, the SP
                                  command must be used to enable
                                  printing.

 PA10,10;                         Begin absolute plotting from
                                  coordinate (10,10).

 PD2500,10,10,1500,10,10;         Set the Pen Down and draw lines
                                  between the specified points.
 <Esc>%0A                         Enter the PCL mode.
 <Esc>E                           Send a reset to end the job and eject
                                  the page.
<!-- PDF page 125 -->

Figure 20-18

Note   If an odd number of coordinates is specified (an X coordinate without
a corresponding Y coordinate), the printer ignores the last unmatched
coordinate

.

Table 20-21

Related Commands               Group

PA, Plot Absolute              The Vector Group

PE, Polyline Encoded

PR, Plot Relative

PU, Pen Up

LA, Line Attributes            Line and Fill Attributes Group

LT, Line Type

PW, Pen Width

SM, Symbol Mode
