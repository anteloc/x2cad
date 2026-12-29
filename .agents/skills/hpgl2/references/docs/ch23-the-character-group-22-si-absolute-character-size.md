# SI, Absolute Character Size

> PCL 5 Printer Language Technical Reference Manual, Part II, Chapter 23 "The Character Group"; PDF pages 318-321.

<!-- PDF page 318 -->

This command specifies the size of labeling characters in
centimeters. Use SI to establish character size independent of P1 and
P2.

         SI width, height[;]

or

         SI [;]

Parameter         Format            Functional Range             Default

width             clamped real      –32768 to 32767              dependent*

height            clamped real      –32768 to 32767              dependent*

* Dependent on the current pitch and font height set by the AD or SD commands.
While SI is in effect, with or without specifying parameter values, the
size of characters in the currently selected font are not affected by
changes in P1 and P2.

-   No Parameters— Character size is as specified by the SD
     (Standard Font Definition) and AD (Alternate Font Definition)
     commands.
-   Width— Specifies the width of the nominal character in
     centimeters. A negative width parameter mirrors labels in the
     right-to-left direction.

Note          Changing character size also changes the width of line used to draw
Stick font characters.

-   Height— Specifies the cap height in centimeters. A negative
     height parameter mirrors labels in the top-to-bottom direction.
Note that in most languages the width of a letter is typically less than
the height. If you set your characters to have a different ‘aspect ratio’,
they may look odd to your readers.

An SI command remains in effect until another SI command is
executed, an SR command is executed, or the printer is initialized
or set to default conditions.
<!-- PDF page 319 -->

Notes   If the (SB1;) command is in effect, an SI command may not be
executed accurately. Labels are rendered using the bitmap font that
most closely approximates the character height or width specified by
SI (character size is determined by height for proportional fonts and
by width for fixed-spaced fonts).

When (SB1;) is in effect, characters cannot be mirrored with negative
SI parameters.

### Example: Using the SI Command

The following example demonstrates the SI command using both
the default Stick typeface and the Univers typeface. The samples
on the left were printed using the Stick font, first using the default
(11.5-point) and then specifying an absolute character size of 1 cm
wide by 1.5 cm high. On the right, a Univers font was used, first at
12-point and scaled to 1 cm by 1.5 cm using the SI command.

Table 23-46 Example: Using the SI Command
<Esc>E                    Reset the printer.
<Esc>%0B                  Enter HP-GL/2 mode.

IN;                       Initialize HP-GL/2 mode.

SP1;                      Select pen number 1. Even though there is
                          no physical pen, the SP command must be
                          used to enable printing.
PA700,3000;               Enter absolute plotting mode and move to
                          (700,3000).

DT#;                      Define the label terminator as the “#”
                          character.

LBPrint#;                 Print the word “Print” in the default font.
PA700,2000;SI1,1.5;       Move to (700,2000), specify an absolute
LBPrint#;                 character size of 1cm wide by 1.5 cm high,
                          and print the word “Print.”

SI;                       Send SI with no parameters to return to
                          the default size.

SD1,21,2,1,4,12,          Designate a 12-point Univers font and
5,0,6,0,7,4148;SS;        select it.
<!-- PDF page 320 -->

Table 23-46 Example: Using the SI Command (continued)

PA4000,3000;             Move to (4000,3000) and print “Print” in
LBPrint#;                12-point Univers.
PA4000,2000;             Move the pen to (4000,2000) and specify
SI1,1.5;LBPrint#;        a character size of 1 cm by 1.5 cm, then
                         print “Print”.
<Esc>%0A                 Enter the PCL mode.
<Esc>E                   Send a reset to end the job and eject the
                         page.

Figure 23-34

The following are examples of negative parameters producing
mirror-images of labels. A negative width parameter mirrors labels in
the right-to-left direction.

         SI-.6,.9;LBPrint#;

Figure 23-35
<!-- PDF page 321 -->

A negative height parameter mirrors labels in the top-to-bottom
direction.

SI.6,-.9;LBPrint#;

Figure 23-36

Negative width and height parameters together mirror labels in both
directions, causing the label to appear to be rotated 180 degrees.

SI-.6,-.9;LBPrint#;

Figure 23-37

Table 23-47

Related Commands                   Group

AD, Alternate Font Definition      The Character Group
CP, Character Plot

DI, Absolute Direction

DR, Relative Direction

LB, Label

SB, Scalable or Bitmap Fonts

SD, Standard Font Definition

SR, Relative Character Size
