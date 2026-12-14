# CP, Character Plot

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 268-272.

<!-- PDF page 268 -->

This command moves the pen the specified number of spaces and
lines from the current pen location. Use CP to position a label for
indenting, centering, etc.

         CP spaces,lines [;]

or

         CP [;]

Parameter         Format             Functional Range       Default

spaces            clamped real       –32768 to 32767        no default

lines             clamped real       –32768 to 32767        no default

The CP (Character Plot) command includes an automatic pen up.
When the command is completed, the original pen up/down status
is restored.

CP moves the pen position in relation to the current position. CP is
a movement command and does not affect the margin; to repeat
the same movement for subsequent labels, you must issue new
CP commands. (For information about the Carriage Return point,
see “Moving to the Carriage Return Point” in the “Printing Labels”
discussion near the beginning of this chapter. For more information
on spaces, lines, and the character cell, refer to “Working with the
Character Cell” earlier in this chapter.)

-   No Parameters— Performs a Carriage Return and Line Feed
     (moves one line down and returns to the Carriage Return point).
-   Spaces— Specifies the number of spaces the pen moves relative
     to the current pen location. Positive values specify the number of
     spaces the pen moves to the right of the current pen position;
     negative values specify the number of spaces the pen moves to
     the left. Right and left are relative to current label direction. The
     space width is uniquely defined for each font; use the ES
     command to adjust the width.

Note          If you are using a proportionally-spaced font, the width of the Space
control code is used.
<!-- PDF page 269 -->

-  Lines — Specifies the number of lines the pen moves relative to
the current pen location. Positive values specify the number of
lines the pen moves up from the current pen position; negative
values specify the number of lines the pen moves down (a value
of –1 is equivalent to a Line Feed). Up and down are relative to
the current label direction. The Line Feed distance is uniquely
defined for each font; use the Extra Space (ES) command to
adjust the height.
When you move the pen up or down a specific number of lines, the
Carriage Return point shifts up or down accordingly.

The illustration below shows the interaction of label direction and the
sign (+/–) of the parameters.

Figure 23-12Interaction of Label Direction and Parameter Sign
<!-- PDF page 270 -->

The following illustration shows the direction of labeling with a vertical
text path (set by (DV1) or (DV1,0); refer to the Define Variable Text
Path (DV) command for more information).

Figure 23-13Labeling with a Vertical Text Path

The following example produces lettering along a line (but not directly
on top of it), and aligns labels along a left margin. Movement of the
Carriage Return point is demonstrated, as well as different methods
of placing the text. The text is placed using the CP command with
parameters, then with a Carriage Return-Line Feed (CR-LF)
combination, and using a CP command without parameters to
emulate a CR-LF.

Table 23-10 Example: Using the CP Command
<Esc>E                   Reset the printer.
<Esc>%0B                Enter HP-GL/2 mode.

IN;                     Initialize HP-GL/2 mode.
SP1;                    Select pen number 1 (black).
<!-- PDF page 271 -->

Table 23-10 Example: Using the CP Command

PA5000,2500;         Specify absolute plotting and move to
PD1500,2500;         (5000,2500); set the pen down and draw
PU;                  a line to (1500,2500); lift the pen.
CP5,.35;             Move the pen 5 spaces to the right and .35
lines up so that the label is placed just above
the line.

DT$,1;               Define a label terminator ($) and specify that
it does not print.

SD1,21,2,1,4,14,5,   Designate a 14-point Univers Bold font and
0,6,3,7,4148;SS;     select it.

LBABOVE THE          Print the first line of text. The label text is
LINE$;               shown on two lines due to the column width
restriction. When coding a single line label, it
should all be placed on one line.

PA2500,2500;         Move the pen to (2500,2500) and draw a dot
WG20,0,360;          marking the new Carriage Return point (360°
black-filled wedge with a diameter of 20 plu).

CP0,-.95LBBELOW      Print the second line; Carriage Return-Line
THE LINECR-LF        Feed; print the third line.
WITH A NEAT$;

CP;LBMARGIN$;        Print the fourth line. Notice how the CP
command without parameters functions as
a CR-LF.
<Esc>%0A             Enter the PCL mode.
<Esc>E               Send a reset to end the job and eject the
page.
<!-- PDF page 272 -->

Figure 23-14

Table 23-11

Related Commands                Group

DI, Absolute Direction          The Character Group

DR, Relative Direction
DV, Define Variable Text Path

ES, Extra Space

LB, Label
LO, Label Origin

SB, Scalable or Bitmap Fonts

SI, Absolute Character Size

SR, Relative Character Size
