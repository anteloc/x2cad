# Selecting a “Pen” and Changing Line Width

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 201-201.

<!-- PDF page 201 -->

Even though the printer does not print with a physical pen as a plotter
does, the printer uses a “logical pen” which emulates the action of a
physical pen. You must use the SP1 (Select Pen) command to draw
black lines on the paper.

You can change the width of the logical pen using the Pen Width (PW)
command. Subsequent lines are drawn using the new width. Use PW
to vary line thicknesses and enhance your plots. You may change
widths as often as you like, without sending an SP command again.

Pen (line) widths can be specified either in millimeters or as a
percentage of the diagonal distance from P1 to P2. Use the WU
(Pen Width Unit Selection) command to select how the pen width
is specified. Since using the WU command defaults the width of
both pens (black and white), send WU before a PW command.
