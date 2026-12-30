# PU, Pen Up

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 20 "The Vector Group"; PDF pages 138-139.

<!-- PDF page 138 -->

This command moves to subsequent points without drawing. Use PU
to move to another location without drawing a connecting line.

        PU X,Y[,...;]

or

        PU [;]

 Parameter              Format    Functional Range       Default

 X,Y coordinates/       current   -2^30 to 2^30 - 1        no default
 increments             units

The PU command emulates a pen plotter which must raise the pen to
prevent drawing stray lines on the page.

-   No Parameters — Prevents drawing subsequent graphics
     commands (unless the command contains an automatic pen
     down).
     • X, Y Coordinates/Increments — Move to the point(s)
       specified. You can specify as many X,Y coordinate pairs as
       you want. When you include more than one coordinate pair,
       the printer moves to each point in the order given.
<!-- PDF page 139 -->

• When you use the Symbol Mode (SM) command, PU draws
  the specified symbol at each X,Y coordinate. When you use
  the polygon mode (PM) command, the X,Y coordinates enter
  the polygon buffer (for use when the polygon is edged or
  filled).
• Coordinates are interpreted in current units: as user-units
  when scaling is on; as plotter units when scaling is off.
• Whether the PU command uses absolute coordinates or
  relative coordinates (increments) depends on the most
  recently executed PA or PR command. If you have not issued
  a PA or PR command, absolute plotting (PA) is used.

Note   If an odd number of coordinates is specified (in other words, an X
coordinate without a corresponding Y coordinate), the printer ignores
the last unmatched coordinate.

Table 20-30

Related Commands                   Group

PA, Plot Absolute                  The Vector Group

PD, Pen Down

PE, Polyline Encoded

PR, Plot Relative

SM, Symbol Mode                    Line and Fill Attributes Group
