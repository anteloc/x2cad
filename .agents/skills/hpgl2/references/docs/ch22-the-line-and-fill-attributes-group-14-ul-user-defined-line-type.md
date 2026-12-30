# UL, User-Defined Line Type

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 22 "The Line and Fill Attributes Group"; PDF pages 240-242.

<!-- PDF page 240 -->

This command creates line types by specifying gap patterns, which
define the lengths of spaces and lines comprising a line type.

            UL index [,gap1,...,gap20;]

 or

            UL [;]

    Parameter        Format      Functional Range       Default

    index            clamped     1 through 8            —
                     integer

    gaps             clamped     0 to 32767             default line
                     real                               types

The UL command allows you to define and store your own line types.
The command does not itself select a line type. Use the LT command
to select the line type once you have defined it with UL.

-    No Parameters — Defaults all line types (refer to the LT
      command).
-    Index — Identifies the number of the line type to be redefined.
      Specifying an index number without gap parameters sets the line
      type identified by the index to the default pattern for that number.
      The index number may not be 0.
      • The index parameter uses absolute values, so (UL-n) is
        the same as (ULn). Redefining a standard fixed line type
        automatically redefines the corresponding adaptive line type.
-    Gaps — Specify alternate pen-down and pen-up stretches in
      the line type pattern; if gaps are numbered starting with 1, odd
      numbered gaps are pen-down moves, even numbered gaps are
      pen-up moves. The first gap is a pen-down move. Gap values are
      converted to percentages of the LT command’s pattern length
      parameter.
      • A maximum of 20 gaps are allowed for each user-defined line
        type. Gap values must be non-negative; a gap value of zero
        produces a dot if specified for an odd numbered gap that is
        preceded or followed by a non-zero even-numbered gap.
        The sum of the gap parameters must be greater than zero.
<!-- PDF page 241 -->

The following example demonstrates redefining and printing a line
type.

Table 22-24 Example: Using the UL Command

<Esc>E                 Reset the printer.

<Esc>%0B               Enter HP-GL/2 mode.

IN;                Initialize HP-GL/2 mode.

SP1;               Select pen number 1. Even though there is no
physical pen, the SP command must be used to
enable printing.

PA4000,3000;       Specify absolute plotting and move to
(4000,3000).

UL8,0,15,0,15,     Redefine the user-defined line type with an
0,15,40,15;        index number of 8; specify the lines and spaces
as follows, in percentages of the line distance:
gap1 as a dot (0%), gap2 as a space (15%),
gap3 as another dot (0%), gap4 as a space
(15%), gap5 as another dot (0%), gap6 as a
space (15%), gap7 as a line (40%), and gap8
as a space (15%).
LT8,10;PU2000,     Specify line type number 8 (just defined), with a
2500;PD5000,       pattern length of 10% of the distance between
2500;              P1 and P2 (in this case, the lower-left and
upper-right corners of the default PCL Picture
Frame); lift the pen and move to (2000,2500);
set the pen down and draw to (5000,2500).

<Esc>%0A               Enter the PCL mode.

<Esc>E                 Send a reset to end the job and eject the page.

Figure 22-24
<!-- PDF page 242 -->

Table 22-25

 Related Commands                     Group

 LA, Line Attributes                  The Line and Fill Attributes Group
 LT, Line Type

Table 22-26 POSSIBLE ERROR CONDITIONS:

 Condition                                     Printer Response

 sum of gap parameters equals zero             ignores command

 a gap is negative                             ignores command

 index = 0 or|index| > 8                       ignores command
