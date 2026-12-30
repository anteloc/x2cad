# SM, Symbol Mode

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 231-233.

<!-- PDF page 231 -->

This command draws the specified symbol at each X,Y coordinate
point using the PA, PD, PE, PR, and PU commands. Use SM to
create scattergrams, indicate points on geometric drawings, and
differentiate data points on multiline graphs.

      SM character[;]

or

      SM [;]

Parameter      Format       Functional Range               Default

character      label        most printing characters       —
                            (decimal codes 33-58,
                            60-126, 161 and 254)*

*Decimal code 59 (the semicolon) is an HP-GL/2 terminator and
cannot be used as a symbol in any symbol set. Use it only to cancel
symbol mode (e.g., (SM;)).

The SM command draws the specified symbol at each X,Y coordinate
point for subsequent PA, PD, PE, PR, and PU commands. The SM
command includes an automatic pen down; after the symbol is drawn,
the pen position and any dashed-line residue are restored.

-    No Parameter—Terminates symbol mode.
-    Character—Draws the specified character centered at each
  subsequent X,Y coordinate. The symbol is drawn in addition
  to the usual function of each HP-GL/2 command.
  • The character is drawn in the font selected at the time the
    vectors are drawn. If you change to a new symbol set, the
    character changes to the corresponding character from the
    new symbol set. The size (SI and SR), slant (SL), and direction
    (DI and DR) commands affect how the character is drawn.
    Specifying a non-printing character cancels symbol mode.
An SM command remains in effect until another SM command is
executed or the printer is initialized or set to default conditions.
<!-- PDF page 232 -->

The following example shows several uses of symbol mode: with the
pen down for a line graph, with the pen up for a scattergram, and with
the pen down for geometric drawings.

Note           Symbol mode works only with the PA, PD, PE, PR, and PU
commands. Notice that the circle and rectangle have symbols only for
the PA command coordinate point.

Table 22-18 Example: Using the Symbol Mode Command

 <Esc>E                    Reset the printer.

 <Esc>%0B                  Enter HP-GL/2 mode.

 IN;                   Initialize HP-GL/2 mode.

 SP1;                  Select pen number 1. Even though there is
                       no physical pen, the SP command must be
                       used to enable printing.

 SM*;PA200,1000;       Enter symbol mode, using the asterisk (*)
 PD200,1230,400,       as the symbol; move to absolute location
 1560;                 (200,1000), set the pen down, and draw first
                       to (200,1230), then to (400,1560).

 PD700,1670,1300,      Place the pen down and draw from the
 1600,1800,2000;       current pen position (400,1560) to
 PU;                   (700,1670), then to (1300,1600), then
                       to (1800,2000); lift the pen.

 SM3;PA700,500,        Enter symbol mode again with “3” as the
 900,450,1300,850;     current symbol; print a “3” in the following
                       locations: (700,500), (900,450), and
                       (1300,850).

 PA1750,1300,2500,     With the pen still up and “3” still the current
 1350;PU;SM;           symbol, print a “3” at (1750,1300) and
                       (2500,1350); lift the pen and exit symbol
                       mode.

 PA3300,1100;PD;       Move to (3300,1100), set the pen down, and
 SMY;PA4400,1890;      enter symbol mode with “Y” as the symbol;
 SMZ;                  draw a line to (4400,1890) and print a “Y”;
                       re-enter symbol mode with “Z” as the current
                       symbol.
<!-- PDF page 233 -->

Table 22-18 Example: Using the Symbol Mode Command

PA4600,1590;SMX;       Draw a line to (4600,1590) and print a “Z”;
PA3300,1100;PU;        specify “X” as the next symbol, move to
(3300,1100), and print an “X”; lift the pen.
SMA;PA4000,400;        Specify “A” as the new symbol and move to
CI400;                 (4000,400); draw a circle with a radius of
400 plu and print an “A” in the center.

SM*;PA2600,700;        Specify “*” as the new symbol and move to
EA1500,200;            (2600,700); edge the outline of a rectangle
and print an “*” at the starting point.

<Esc>%0A                   Enter the PCL mode.

<Esc>E                     Send a reset to end the job and eject the
page.

Figure 22-21

Table 22-19

Related Commands                   Group
PA, Plot Absolute                  The Vector Group

PD, Pen Down

PE, Polyline Encoded
PR, Plot Relative

PU, Pen Up
