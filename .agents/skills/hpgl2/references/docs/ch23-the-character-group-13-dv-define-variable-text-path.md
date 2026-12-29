# DV, Define Variable Text Path

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 290-294.

<!-- PDF page 290 -->

This command specifies the text path for subsequent labels and the
direction of Line Feeds as either right, left, up, or down. Use DV to
“stack” characters in a column.

         DV path[,line;]

or

         DV [;]

                                 Functional
Parameter         Format         Range           Default

path              clamped        0, 1, 2, or 3   0
                  integer                        (horizontal)

line              clamped        0 or 1          0
                  integer                        (normal Line Feed)

The DV command determines the text path, the direction that the
current location moves after each character is drawn and the direction
that the Carriage Return point moves when a Line Feed is included in
the label string.

-   No Parameter— Defaults the text path to horizontal (not stacked)
     with normal Line Feed. Equivalent to (DV0,0).
-   Path— Specifies the location of each character with respect to
     the preceding character, relative to the labeling direction defined
     by the DI or DR commands. The text path set by DV is not
     affected by changes in P1 and P2.
     • 0 — 0 degrees.(Right) Within a label, each character begins
       to the right of the previous character. This is a horizontal text
       path (unless altered by DI or DR).
     • 1 — –90 degrees.(Down) Within a label, each character
       begins below the previous character. This is a vertical text path
       (unless altered by DI or DR).
     • 2 — –180 degrees.(Left) Within a label, each character begins
       to the left of the previous character. This is a horizontal text
       path (unless altered by DI or DR).
<!-- PDF page 291 -->

• 3 — –270 degrees.(Up) Within a label, each character begins
  above the previous character. This is a vertical text path
  (unless altered by DI or DR).
The following illustration shows the four text paths.

Figure 23-26Four Text Paths

-  Line— Specifies the location of each character with respect to
the preceding character, relative to the labeling direction defined
by the DI or DR commands.
-  0 — –90 degrees.(Normal Line Feed) Sets the direction of Line
Feeds –90 degrees with respect to the text path.
<!-- PDF page 292 -->

Figure 23-27DV Command Character Position for Normal (0)
              Parameter

-  0 — +90 degrees.(Reverse Line Feed) Sets the direction of Line
    Feeds +90 degrees with respect to the text path.

Figure 23-28DV Command Character Position for Normal (90)
              Parameter
<!-- PDF page 293 -->

### Example: Using the DV Command

The following example illustrates how Line Feeds and Carriage
Returns affect vertical labels. Horizontal labels are shown for
comparison.

Table 23-24 Example: Using the DV Command
<Esc>E                Reset the printer.
<Esc>%0B              Enter HP-GL/2 mode.

IN;                   Initialize HP-GL/2 mode.

SP1;                  Select pen number 1. Even though there is no
physical pen, the SP command must be used
to enable printing.
PA2000,3000;DV1;      Specify absolute plotting and move to
(2000,3000). Define the text path so that each
character begins below the previous
character (vertical text path).

DT@;                  Define the “@” character as the label
terminator (non-printing).

LBABC CR-LF@;         Print ABC, followed by a Carriage Return/Line
Feed (CR-LF).

LBDEF LF@;            Print DEF, followed by a Line Feed.

LBGHI LF@;            Print GHI, followed by a Line Feed.

LO3;                  Change the label Origin to 3 (the default LO1
was used prior to this).

LBJKL@                Print JKL.

LO1;                  Return to the default label Origin (LO1).

PA4000,3000;DV0;      Move to (4000,3000) and define the text path
so that each character begins to the right of
the previous one (horizontal [default] text
path).

LBABC CR-LF@;         Print ABC, followed by CR-LF.

LBDEF LF@;            Print DEF, followed by Line Feed.

LBGHI@;               Print GHI (without CR or LF).
<!-- PDF page 294 -->

Table 23-24 Example: Using the DV Command (continued)
<Esc>%0A              Enter the PCL mode.
<Esc>E                Send a reset to end the job and eject the
                      page.

Figure 23-29

Table 23-25

Related Commands                  Group

CP, Character Plot                The Character Group

DI, Absolute Direction

DR, Relative Direction
LB, Label

LO, Label Origin

Note          Used with specific LO (Label Origin) settings, labels can be
concatenated (see LO command description, later in this chapter).
