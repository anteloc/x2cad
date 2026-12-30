# SL, Character Slant

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 322-324.

<!-- PDF page 322 -->

This command specifies the slant at which labels are drawn. Use SL
to create slanted text for emphasis, or to re-establish upright labeling
after an SL command with parameters has been in effect. (Note that
the SL command has no effect when an (SB1;) command is in effect.)

         SL tangent of angle[;]

or

         SL [;]

Table 23-48

Parameter           Format           Functional Range       Default

tangent of angle    clamped real     –32768 to 32767        0

The printer interprets the parameters as follows:

-   No Parameter– Defaults the slant to zero (no slant). Equivalent
     to (SL0).
-   Tangent of Angle– Interpreted as an angle θ from vertical. The
     base of the character always stays on the horizontal as shown in
     the following illustration.

Figure 23-38Character Slant
<!-- PDF page 323 -->

The SL command only affects each character relative to an imaginary
line beside the label. The direction or placement of the label on the
drawing does not affect the SL command; neither do the settings of
P1 and P2. The DI and DR commands, however, do affect the slant
direction, since the base of a character always stays on the baseline
of the label.

You can specify the actual tangent value, or you can use the TAN
function available in most computer languages.

An SL command remains in effect until another SL command is
executed, or the printer is initialized or set to default conditions.

### Example: Using the SL Command

The following example illustrates the Slant command using a tangent
value listed in the previous table.

Note   Many languages require that tangents be calculated in radians.
Consult your programming language documentation if you are
not familiar with your language’s tangent function.

Table 23-49 Example: Using the SL Command
<Esc>E                     Reset the printer.
<Esc>%0B                   Enter HP-GL/2 mode.

IN;                        Initialize HP-GL/2 mode.

SP1;                       Select pen number 1. Even though there is
no physical pen, the SP command must be
used to enable printing.
SD1,21,2,1,4,25,           Designate the 25-point CG Times font as
5,0,6,0,7,4101;            the standard (primary) font.

SI.7,1;PA1000,1000;        Set the absolute character size to .7 cm
wide by 1 cm high; establish absolute
plotting and move to (1000,1000).

DT#,1;                     Specify a label terminator (#).
SL.36;LBSlant#;            Set the slant angle for 20° from vertical
(forward slant), and print “Slant.”
<!-- PDF page 324 -->

Table 23-49 Example: Using the SL Command (continued)

PA1000,300;              Move to (1000,300), change the slant
SL-.36;LBSlant#;         angle to -20° from upright and print “Slant.”
<Esc>%0A                 Enter the PCL mode.
<Esc>E                   Send a reset to end the job and eject the
                         page.

Figure 23-39

Table 23-50

Related Commands                   Group

SB, Scalable or Bitmap Fonts       The Character Group

DI, Absolute Direction

DR, Relative Direction

LB, Label
