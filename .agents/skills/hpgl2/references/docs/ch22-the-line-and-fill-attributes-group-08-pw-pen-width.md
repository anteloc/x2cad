# PW, Pen Width

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 225-227.

<!-- PDF page 225 -->

This command specifies a new width for the logical pen. Subsequent
lines are drawn in this new width. Use PW to vary your lines and
enhance your drawings. Pen width can be specified as a fixed value
or relative to the distance between P1 and P2. The pen width units
are selected via the WU command (the default is metric-millimeters).

            PW width[,pen;]

or

            PW [;]

    Parameter        Format            Functional Range          Default

    width            clamped real      -32768 to 32767           Dependent1

    pen              integer           0 or 1                    1 (Black)

1.    Dependent on the mode set by the Pen Width Unit Selection (WU)
      command: if mode is metric, default width is 0.35 mm; if mode is relative,
      default width is 0.1% of the diagonal distance from P1 to P2.

You may change the pen width as often as you like, without sending
another SP command. If the pen is down when you change the width,
the new width takes effect at the next line. If you use WU to change
the type of units used for the width parameter (metric or relative),
send the WU command before PW.

-    No Parameters- Defaults the pen line width according to the
      current units set by WU: 0.35 mm if metric; .1% of the diagonal
      distance from P1 to P2 if relative.
-    Width- Specifies the line width. When the parameter is zero, the
      printer assumes the thinnest line width (1 dot wide).
      • Metric widths are scaled by the ratio of the size of the PCL
        Picture Frame to the HP-GL/2 plot size. For example, if the
        HP-GL/2 plot size is twice as large as the PCL Picture Frame,
        “WU;PW.3;” sets the width of vectors to 0.15mm. (If the ratios
        are different for the X and Y axes, the smaller ratio is used. If
        the width is less than the thinnest available, then the thinnest
        width is used.)
<!-- PDF page 226 -->

-     Pen- Specifies the pen number to which the new width applies. If
       the pen parameter is not specified, the printer applies the width to
       both pens. Specifying pen numbers other than 0 or 1 causes the
       printer to ignore the command.

Note           Pen width does not set the width of lines for drawing labels (unless
the stroke weight value is set to 9999 [Stick/Arc fonts only]). The width
of character lines is determined by the stroke weight attribute of the
Alternate Font Definition (AD) or Standard Font Definition (SD)
commands.

A PW command remains in effect until another PW command or a
WU command is executed. PW is not defaulted by the Default Values
(DF) command.

Table 22-14 Example: Using the PW Command

 <Esc>E                         Reset the printer.

 <Esc>%0B                       Enter HP-GL/2 mode.

 IN;                        Initialize HP-GL/2 mode.

 SP1;                       Select pen number 1. Even though there is
                            no physical pen, the SP command must be
                            used to enable printing.
 PA3500,2500;               Specify absolute plotting and move the pen
                            to (3500,2500).

 PW1.5;PD4500,2800          Select a pen width of 1.5 mm. Set the pen
 , 4500,1800,3500,          down and draw a line from the current
 1500,3500,2500;            position to (4500,2800), then (4500,1800),
                            next to (3500,1500), and then to
                            (3500,2500).

 PW.8;PD2300,2900,          Set the pen width to .8 mm. Place the pen
 2300,1900,3500,            down and print a line to (2300,2900), then
 1500;                      to (2300,1900), and finally to (3500,1500).

 PW.5;PU2300,2900;          Set the pen width to .5 mm, lift the pen, and
 PD3300,3200,4500,          move to (2300,2900). Set the pen down
 2800;                      and draw a line to (3300,3200) and then
                            another line to (4500,2800).

 PW.25;PU4500,1800;         Set the pen width to .25 mm, lift the pen,
 PD3500,2100;               and move to (4500,1800). Set the pen
                            down and print a line to (3500,2100).
<!-- PDF page 227 -->

Table 22-14 Example: Using the PW Command (continued)

<Esc>%0A                   Enter the PCL mode.

<Esc>E                     Send a reset to end the job and eject the
page.

Figure 22-19

Table 22-15

Related Commands                 Group

SP, Select Pen                   The Line and Fill Attributes
          Group

SV, Screened Vectors

WU, Pen Width Unit Selection
