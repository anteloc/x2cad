# LO, Label Origin

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 306-310.

<!-- PDF page 306 -->

This command positions labels relative to the current pen location.
Use the LO command to center, left justify, or right justify labels. The
label can be drawn above or below the current pen location and can
also be offset by an amount equal to .25 times the point size (or 16
grid units [0.33 times the point size] for the Stick font).

        LO position[;]

or

        LO [;]

Parameter        Format             Functional Range          Default

position         clamped integer    1 to 9                    1
                                    11 to 19
                                    21

The printer interprets the parameters as follows:

-   No Parameters— Defaults the label origin. Equivalent to (LO1).
-   Position— The position numbers are graphically illustrated
     below. Each dot represents the current pen location.
The label positions LO 11 through LO 19 differ from LO 1 through LO
9 only in that the labels are offset from the current pen location.

The label position 21 provides a PCL-compatible label origin. The
character(s) are printed at the same location as in PCL.

Notes         Label origins do not change text path. To change the text path, use
the Define Variable Text Path (DV) command.

Label position 21 is not shown in Figure 23-33 because the exact
location is dependent on the PCL position.
<!-- PDF page 307 -->

Figure 23-33Label Origin Positioning

> Transcription of Figure 23-33 (read from the page image, PDF page 307). The label's character cells form a box; the position number
> says which point of that box is placed on the current pen location (grid of 3 x 3 points, numbered column by column):
>
> | | left | center | right |
> |---|---|---|---|
> | top | 3 | 6 | 9 |
> | middle | 2 | 5 | 8 |
> | bottom | 1 | 4 | 7 |
>
> Positions 11 to 19 use the same layout but the label is moved outward from the pen location by the offset (the figure shows
> 13/16/19 above, 12/15/18 middle, 11/14/17 below). LO1 (the default) starts the label at its bottom-left. The figure is drawn for the four text
> paths, rotated with the text.

Each time an LO command is sent, the Carriage Return point is
updated to the location the pen was in when the LO command was
received. The current pen location (but not the Carriage Return point)
is updated after each character is drawn and the pen automatically
moves to the next character origin. If you want to return a pen to its
previous location prior to the next label command, you can send a
Carriage Return after the label text but before the label terminator.

When you embed Carriage Return characters in a label, each portion
of the label is positioned according to the label origin, just as if they
were written as separate label commands.

An LO command remains in effect until another LO command is
executed, or the printer is initialized or set to default conditions.

Table 23-34 Example: Using the LO Command
<Esc>E                                  Reset the printer.
<Esc>%0B                                Enter HP-GL/2 mode.
IN;                                     Initialize HP-GL/2 mode.

SP1;SC-4000,4000,                       Select pen number 1;
-5000,5000;                             specify scaling by assigning
(-4000,-5000) to P1 and
(4000,5000) to P2.
<!-- PDF page 308 -->

Table 23-34 Example: Using the LO Command (continued)

SI.17,.26;PA0,500;                Set the absolute character
                                  size to .17 cm wide by .26 cm
                                  high; move to (0,500).

PD-500,0,0,-500,                  Set the pen down and draw
500,0,0,500;                      lines from (0,500) to (-500,0),
                                  to (0,-500), to (500,0), and
                                  then to (0,500).

DT#;                              Define label terminator as “#”
                                  character.

CI10;LO4; LBCentered on point#;   Draw a small circle (radius –
                                  10 plu) to represent the label
                                  origin point, specify a label
                                  origin of 4, and print
                                  “Centered on point.”

PU-500,0;CI10; LO18;              Lift the pen and move to
                                  (-500,0), draw another small
                                  circle, and specify a label
                                  origin of 18.
LBLeft center offset#;            Print “Left center offset.”

PU0,-500;CI10; LO13;              Lift the pen, draw another
                                  small circle, and specify label
                                  origin number 13.

LBRight offset from point#;       Print “Right offset from point.”

PA500,0;CI10;LO3;                 Move to (500,0), draw another
                                  small circle (dot), and specify
                                  label origin number 3.

LBRight hang from point#;         Print the last label, “Right
                                  hang from point”.
<Esc>%0A                          Enter the PCL mode.
<Esc>E                            Send a reset to end the job
                                  and eject the page.
<!-- PDF page 309 -->

The pen position at the end of the label string depends on whether
two successive LB commands concatenate together as though only
one label was given. The DV/LO combinations which permit
concatenation are:

Table 23-35

Text Path                            Label Origin

DV0 (right)                          LO’s 1,2,3, and 11,12,13,21

DV1 (down)                           LO’s 3,6,9, and 13,16,19

DV2 (left)                           LO’s 7,8,9, and 17,18,19

DV3 (up)                             LO’s 1,4,7, and 11,14,17,21

The following two rules determine where the pen is positioned after a
label string is drawn. Rule 1 is for DV/LO combinations which permit
concatenation; rule 2 clarifies other DV/LO combinations:

1   If a concatenation combination is specified, the pen position is
updated to give the normal delta X space between the last
character of the first label, and the first character of the second
label.

Note   For proportional fonts that use a pair-wise spacing table, the pen
position is updated using an average delta X space.

2   If a non-concatenation combination is specified, the pen position
that existed immediately prior to the LB command is restored.
<!-- PDF page 310 -->

Table 23-36

Related Commands                      Group

CP, Character Plot                    The Character Group

DV, Define Variable Text Path

LB, Label
